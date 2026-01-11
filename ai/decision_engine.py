# ai/decision_engine.py
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from ai.ollama.client import OllamaClient
from ai.ollama.parser import parse_decision
from apis.news.aggregator import get_news_impact
from config.settings import settings
from storage.policy import init_policy_table, get_policy
from utils.logger import setup_logger

from learning.calibration import (
    compute_dynamic_threshold,
    apply_action_weighting,
    apply_regime_scaling,
)
from learning.calibration_curves import apply_calibration_map

log = setup_logger("decision-engine")

PROMPT_PATH = Path("ai/ollama/prompts/decision.txt")

DEFAULT_REFLECTION_POLICY: Dict[str, Any] = {
    "threshold_delta": 0.0,
    "action_adjust": {"BUY": 0.0, "SELL": 0.0, "HOLD": 0.0},
    "regime_adjust": {},
    "notes": [],
}

DEFAULT_NEWS_POLICY: Dict[str, Any] = {
    "news_confidence_scale": 1.0,
    "high_risk_dampening": 0.95,
    "ignore_news_when": [],
    "notes": [],
}


def _normalize_mapping(mapping: Any) -> List[Tuple[float, float]]:
    """
    Accepts mapping saved as:
    - [(x,y), ...]
    - [[x,y], ...]
    Returns a safe list of float tuples.
    """
    if not isinstance(mapping, list) or not mapping:
        return []

    out: List[Tuple[float, float]] = []
    for p in mapping:
        if isinstance(p, (list, tuple)) and len(p) == 2:
            x, y = p[0], p[1]
            try:
                out.append((float(x), float(y)))
            except Exception:
                continue

    out.sort(key=lambda t: t[0])
    return out


class DecisionEngine:
    def __init__(self) -> None:
        self.llm = OllamaClient()
        init_policy_table()

    def decide(self, symbol: str, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Returns:
          { symbol, action, confidence, threshold, passed_gate, reasons, regime, news }
        """
        # -----------------------------
        # Base LLM decision
        # -----------------------------
        prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
        payload = json.dumps({"symbol": symbol, **features}, ensure_ascii=False)
        prompt = prompt_template.replace("{{FEATURES_JSON}}", payload)

        raw = self.llm.generate(prompt=prompt, temperature=0.1)
        base = parse_decision(raw)

        action = str(base.get("action", "HOLD")).upper()
        confidence = float(base.get("confidence", 0.5))
        reasons = base.get("reasons", [])
        if not isinstance(reasons, list):
            reasons = [str(reasons)]

        # -----------------------------
        # Reflection policy (Phase 5)
        # -----------------------------
        reflection_policy = get_policy("reflection_policy", DEFAULT_REFLECTION_POLICY)
        if not isinstance(reflection_policy, dict):
            reflection_policy = DEFAULT_REFLECTION_POLICY

        action_adjust = reflection_policy.get("action_adjust", {})
        if isinstance(action_adjust, dict):
            confidence += float(action_adjust.get(action, 0.0) or 0.0)

        # -----------------------------
        # News impact (Phase 6 + 6.1)
        # -----------------------------
        news = get_news_impact(symbol)
        if not isinstance(news, dict):
            news = {}

        news_impact = news.get("impact", {})
        if not isinstance(news_impact, dict):
            news_impact = {}

        news_sentiment = float(news_impact.get("sentiment", 0.0) or 0.0)
        news_risk = float(news_impact.get("risk", 0.0) or 0.0)
        news_adjust = float(news_impact.get("confidence_adjust", 0.0) or 0.0)

        confidence += news_adjust

        news_policy = get_policy("news_policy", DEFAULT_NEWS_POLICY)
        if not isinstance(news_policy, dict):
            news_policy = DEFAULT_NEWS_POLICY

        scale = float(news_policy.get("news_confidence_scale", 1.0) or 1.0)
        risk_damp = float(news_policy.get("high_risk_dampening", 0.95) or 0.95)

        confidence *= scale
        if news_risk > 0.6:
            confidence *= risk_damp

        # -----------------------------
        # Regime scaling (Phase 7.3 input)
        # -----------------------------
        regime = str(features.get("regime", "sideways") or "sideways")
        confidence = apply_regime_scaling(confidence, action, regime)

        # (optional debug)
        log.info(f"{symbol} regime={regime}")

        # -----------------------------
        # Action performance weighting
        # -----------------------------
        confidence = apply_action_weighting(confidence, action)

        # -----------------------------
        # Global calibration (Phase 7.2)
        # -----------------------------
        cal = get_policy("confidence_calibration", {})
        if isinstance(cal, dict):
            global_map = _normalize_mapping(cal.get("mapping", []))
            if global_map:
                confidence = apply_calibration_map(confidence, global_map)

        # -----------------------------
        # Clamp confidence
        # -----------------------------
        confidence = max(0.0, min(1.0, float(confidence)))

        # -----------------------------
        # Regime calibration + base threshold (Phase 7.3.1)
        # -----------------------------
        regime_policy = get_policy("regime_confidence_calibration", {})
        dyn_threshold: float

        if isinstance(regime_policy, dict):
            regime_cfg = regime_policy.get(regime)
        else:
            regime_cfg = None

        if isinstance(regime_cfg, dict):
            regime_map = _normalize_mapping(regime_cfg.get("mapping", []))
            if regime_map:
                confidence = apply_calibration_map(confidence, regime_map)

            dyn_threshold = float(
                regime_cfg.get("base_threshold", settings.CONFIDENCE_THRESHOLD)
                or settings.CONFIDENCE_THRESHOLD
            )
        else:
            dyn_threshold = compute_dynamic_threshold(settings.CONFIDENCE_THRESHOLD)

        # -----------------------------
        # Action floors per regime (Phase 7.4)
        # -----------------------------
        floors_by_regime = get_policy("action_floors_by_regime", {})
        floor = 0.0

        if isinstance(floors_by_regime, dict):
            floor_cfg = floors_by_regime.get(regime, {})
            if isinstance(floor_cfg, dict):
                floor = float(floor_cfg.get(action, 0.0) or 0.0)

        dyn_threshold = max(float(dyn_threshold), float(floor))

        # -----------------------------
        # Reflection threshold delta still applies
        # -----------------------------
        thr_delta = float(reflection_policy.get("threshold_delta", 0.0) or 0.0)
        dyn_threshold = max(0.65, min(0.90, float(dyn_threshold) + thr_delta))

        passed = float(confidence) >= float(dyn_threshold)

        # -----------------------------
        # Final decision payload
        # -----------------------------
        return {
            "symbol": symbol,
            "action": action,
            "confidence": round(float(confidence), 4),
            "threshold": round(float(dyn_threshold), 4),
            "passed_gate": bool(passed),
            "reasons": reasons,
            "regime": regime,
            "news": {
                "sentiment": float(news_sentiment),
                "risk": float(news_risk),
                "confidence_adjust": float(news_adjust),
                "signals": (
                    news_impact.get("signals", [])
                    if isinstance(news_impact.get("signals", []), list)
                    else []
                ),
            },
        }
