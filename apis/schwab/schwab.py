# apis/schwab/schwab.py
import time
import requests
from typing import Optional
from config.settings import settings


class SchwabClient:
    def __init__(self) -> None:
        self.access_token: Optional[str] = None
        self.expires_at: float = 0.0

    def _is_token_valid(self) -> bool:
        return (
            self.access_token is not None
            and time.time() < self.expires_at
        )

    def _get_token(self) -> str:
        if self._is_token_valid():
            return self.access_token  # type: ignore

        url = f"{settings.SCHWAB_BASE_URL}/v1/oauth/token"

        payload = {
            "grant_type": "client_credentials",
            "client_id": settings.SCHWAB_CLIENT_ID,
            "client_secret": settings.SCHWAB_CLIENT_SECRET,
        }

        r = requests.post(url, data=payload, timeout=10)
        r.raise_for_status()

        data: dict = r.json()
        token = data.get("access_token")

        if not isinstance(token, str):
            raise RuntimeError("Schwab token missing or invalid")

        self.access_token = token
        self.expires_at = time.time() + float(data.get("expires_in", 1800))

        return self.access_token
