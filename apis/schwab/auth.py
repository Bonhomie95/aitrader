import time
import requests
from typing import Optional
from config.settings import settings

class SchwabAuth:
    def __init__(self) -> None:
        self.access_token: Optional[str] = None
        self.expires_at: float = 0.0

    def is_valid(self) -> bool:
        return (
            self.access_token is not None
            and time.time() < self.expires_at
        )

    def get_token(self) -> str:
        if self.is_valid():
            return self.access_token  # type: ignore

        url = f"{settings.SCHWAB_BASE_URL}/v1/oauth/token"

        payload = {
            "grant_type": "client_credentials",
            "client_id": settings.SCHWAB_CLIENT_ID,
            "client_secret": settings.SCHWAB_CLIENT_SECRET,
        }

        response = requests.post(url, data=payload, timeout=10)
        response.raise_for_status()

        data: dict = response.json()

        token = data.get("access_token")
        if not isinstance(token, str):
            raise RuntimeError("Invalid Schwab token response")

        self.access_token = token
        self.expires_at = time.time() + float(data.get("expires_in", 1800))

        return self.access_token
