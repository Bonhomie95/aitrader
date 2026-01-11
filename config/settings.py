from dataclasses import dataclass
import os


@dataclass
class Settings:
    # -----------------
    # Environment
    # -----------------
    ENV: str = os.getenv("ENV", "dev")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # -----------------
    # Trading logic
    # -----------------
    CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.70"))
    PREDICTION_HORIZON: str = os.getenv(
        "PREDICTION_HORIZON", "swing"
    )  # intraday | swing | long

    # -----------------
    # Evaluation horizon (Phase 5.1)
    # intraday: 60m
    # swing: 1440m (1 day)
    # long: 10080m (7 days)
    # -----------------
    HORIZON_INTRADAY_MINUTES: int = int(os.getenv("HORIZON_INTRADAY_MINUTES", "60"))
    HORIZON_SWING_MINUTES: int = int(os.getenv("HORIZON_SWING_MINUTES", "1440"))
    HORIZON_LONG_MINUTES: int = int(os.getenv("HORIZON_LONG_MINUTES", "10080"))

    # -----------------
    # Schwab — Market Data (ACTIVE)
    # -----------------
    SCHWAB_MD_CLIENT_ID: str = os.getenv("SCHWAB_MD_CLIENT_ID", "")
    SCHWAB_MD_CLIENT_SECRET: str = os.getenv("SCHWAB_MD_CLIENT_SECRET", "")
    SCHWAB_MD_REDIRECT_URI: str = os.getenv("SCHWAB_MD_REDIRECT_URI", "")
    SCHWAB_MD_REFRESH_TOKEN: str = os.getenv("SCHWAB_MD_REFRESH_TOKEN", "")

    # NEWSAPI
    NEWS_GENERIC_API_KEY: str = os.getenv("NEWS_GENERIC_API_KEY", "")

    # FINNHUB & FMP
    FINNHUB_API_KEY: str = os.getenv("FINNHUB_API_KEY", "d3v6gvpr01qt2ctoahj0d3v6gvpr01qt2ctoahjg")
    FMP_API_KEY: str = os.getenv("FMP_API_KEY", "")

    # -----------------
    # Schwab — Accounts & Trading (FUTURE)
    # -----------------
    SCHWAB_TR_CLIENT_ID: str = os.getenv("SCHWAB_TR_CLIENT_ID", "")
    SCHWAB_TR_CLIENT_SECRET: str = os.getenv("SCHWAB_TR_CLIENT_SECRET", "")
    SCHWAB_TR_REDIRECT_URI: str = os.getenv("SCHWAB_TR_REDIRECT_URI", "")
    SCHWAB_TR_REFRESH_TOKEN: str = os.getenv("SCHWAB_TR_REFRESH_TOKEN", "")

    # -----------------
    # Schwab API base
    # -----------------
    SCHWAB_BASE_URL: str = "https://api.schwabapi.com"

    # -----------------
    # Runtime
    # -----------------
    CACHE_TTL_SECONDS: int = int(os.getenv("CACHE_TTL_SECONDS", "60"))
    # Signal export
    SIGNAL_OUT_DIR: str = os.getenv("SIGNAL_OUT_DIR", "./signals")
    SIGNAL_EXPORT_JSONL: bool = os.getenv("SIGNAL_EXPORT_JSONL", "1") == "1"
    SIGNAL_EXPORT_CSV: bool = os.getenv("SIGNAL_EXPORT_CSV", "1") == "1"
    SIGNAL_EXPORT_WEBHOOK: bool = os.getenv("SIGNAL_EXPORT_WEBHOOK", "0") == "1"
    SIGNAL_WEBHOOK_URL: str = os.getenv("SIGNAL_WEBHOOK_URL", "")

    # Paper trading
    PAPER_START_BALANCE: float = float(os.getenv("PAPER_START_BALANCE", "100000"))
    PAPER_POSITION_RISK: float = float(os.getenv("PAPER_POSITION_RISK", "0.01"))


settings = Settings()


def horizon_minutes() -> int:
    """
    Returns evaluation horizon in minutes based on prediction horizon.
    """
    if settings.PREDICTION_HORIZON == "intraday":
        return settings.HORIZON_INTRADAY_MINUTES
    if settings.PREDICTION_HORIZON == "long":
        return settings.HORIZON_LONG_MINUTES
    return settings.HORIZON_SWING_MINUTES
