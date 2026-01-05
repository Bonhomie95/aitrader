# ai/decision_engine.py
import json
from pathlib import Path
from typing import Any, Dict

from ai.ollama.client import OllamaClient
from ai.ollama.parser import parse_decision
from apis.news.aggregator import get_news_impact
from config.settings import settings
from storage.policy import init_policy_table, get_policy
from learning.calibration import (
    compute_dynamic_threshold,
    apply_action_weighting,
    apply_regime_scaling,
)
from learning.calibration_curves import apply_calibration_map


PROMPT_PATH = Path("ai/ollama/prompts/decision.txt")

DEFAULT_REFLECTION_POLICY = {
    "threshold_delta": 0.0,
    "action_adjust": {"BUY": 0.0, "SELL": 0.0, "HOLD": 0.0},
    "regime_adjust": {},
    "notes": [],
}

DEFAULT_NEWS_POLICY = {
    "news_confidence_scale": 1.0,
    "high_risk_dampening": 0.95,
    "ignore_news_when": [],
    "notes": [],
}


class DecisionEngine:
    def __init__(self) -> None:
        self.llm = OllamaClient()
        init_policy_table()

    def decide(self, symbol: str, features: Dict[str, Any]) -> Dict[str, Any]:
        # --------------------------------------------------
        # Base LLM decision
        # --------------------------------------------------
        prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
        payload = json.dumps({"symbol": symbol, **features}, ensure_ascii=False)
        prompt = prompt_template.replace("{{FEATURES_JSON}}", payload)

        raw = self.llm.generate(prompt=prompt, temperature=0.1)
        base = parse_decision(raw)

        action: str = base["action"]
        confidence: float = float(base["confidence"])
        reasons = base.get("reasons", [])

        # --------------------------------------------------
        # Reflection policy (Phase 5)
        # --------------------------------------------------
        reflection_policy = get_policy("reflection_policy", DEFAULT_REFLECTION_POLICY)

        action_adjust = reflection_policy.get("action_adjust", {})
        if isinstance(action_adjust, dict):
            confidence += float(action_adjust.get(action, 0.0) or 0.0)

        # --------------------------------------------------
        # News impact (Phase 6)
        # --------------------------------------------------
        news = get_news_impact(symbol)
        news_impact = news.get("impact", {})

        news_sentiment = float(news_impact.get("sentiment", 0.0))
        news_risk = float(news_impact.get("risk", 0.0))
        news_adjust = float(news_impact.get("confidence_adjust", 0.0))

        confidence += news_adjust

        # --------------------------------------------------
        # News-aware reflection (Phase 6.1)
        # --------------------------------------------------
        news_policy = get_policy("news_policy", DEFAULT_NEWS_POLICY)

        scale = float(news_policy.get("news_confidence_scale", 1.0))
        risk_damp = float(news_policy.get("high_risk_dampening", 0.95))

        confidence *= scale

        if news_risk > 0.6:
            confidence *= risk_damp

        # --------------------------------------------------
        # Regime scaling (trend-aware)
        # --------------------------------------------------
        regime = str(features.get("trend", "unknown"))
        confidence = apply_regime_scaling(confidence, action, regime)

        # --------------------------------------------------
        # Action performance weighting
        # --------------------------------------------------
        confidence = apply_action_weighting(confidence, action)

        # --------------------------------------------------
        # Global confidence calibration (Phase 7.2)
        # --------------------------------------------------
        cal = get_policy("confidence_calibration", {})
        mapping = cal.get("mapping", [])
        if isinstance(mapping, list) and mapping:
            confidence = apply_calibration_map(confidence, mapping)

        # --------------------------------------------------
        # Clamp confidence
        # --------------------------------------------------
        confidence = max(0.0, min(1.0, confidence))

        # --------------------------------------------------
        # Regime-aware gating (Phase 7.3)
        # --------------------------------------------------
        regime_policy = get_policy("regime_confidence_calibration", {})
        regime_cfg = regime_policy.get(regime)

        if isinstance(regime_cfg, dict):
            mapping = regime_cfg.get("mapping", [])
            if isinstance(mapping, list) and mapping:
                confidence = apply_calibration_map(confidence, mapping)

            dyn_threshold = float(
                regime_cfg.get("base_threshold", settings.CONFIDENCE_THRESHOLD)
            )
        else:
            dyn_threshold = compute_dynamic_threshold(settings.CONFIDENCE_THRESHOLD)

        # Reflection threshold delta
        thr_delta = float(reflection_policy.get("threshold_delta", 0.0) or 0.0)
        dyn_threshold = max(0.65, min(0.85, dyn_threshold + thr_delta))

        passed = confidence >= dyn_threshold

        # --------------------------------------------------
        # Final decision payload
        # --------------------------------------------------
        return {
            "symbol": symbol,
            "action": action,
            "confidence": round(confidence, 4),
            "threshold": round(dyn_threshold, 4),
            "passed_gate": passed,
            "reasons": reasons,
            "regime": regime,
            "news": {
                "sentiment": news_sentiment,
                "risk": news_risk,
                "confidence_adjust": news_adjust,
                "signals": news_impact.get("signals", []),
            },
        }
