from dataclasses import dataclass
import os

@dataclass
class Settings:
    ENV: str = os.getenv("ENV", "dev")

    # Trading logic
    CONFIDENCE_THRESHOLD: float = 0.70
    PREDICTION_HORIZON: str = "swing"  # intraday | swing | long

    # Schwab
    SCHWAB_CLIENT_ID: str = os.getenv("SCHWAB_CLIENT_ID", "")
    SCHWAB_CLIENT_SECRET: str = os.getenv("SCHWAB_CLIENT_SECRET", "")
    SCHWAB_REDIRECT_URI: str = os.getenv(
        "SCHWAB_REDIRECT_URI",
        "https://localhost/callback"
    )
    SCHWAB_BASE_URL: str = "https://api.schwabapi.com"

    # Runtime
    CACHE_TTL_SECONDS: int = 60
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()
