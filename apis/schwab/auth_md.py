import time
import requests
from typing import Optional
from config.settings import settings


class SchwabMarketDataOAuth:
    def __init__(self) -> None:
        self._access_token: Optional[str] = None
        self._expires_at: float = 0.0

    def _token_valid(self) -> bool:
        return self._access_token is not None and time.time() < self._expires_at

    def get_access_token(self) -> str:
        if self._token_valid():
            return self._access_token  # type: ignore

        url = "https://api.schwabapi.com/v1/oauth/token"

        payload = {
            "grant_type": "client_credentials",
            "client_id": settings.SCHWAB_MD_CLIENT_ID,
            "client_secret": settings.SCHWAB_MD_CLIENT_SECRET,
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        }

        r = requests.post(url, data=payload, headers=headers, timeout=10)

        # 👇 ADD THIS TEMP DEBUG
        if r.status_code != 200:
            print("STATUS:", r.status_code)
            print("BODY:", r.text)

        r.raise_for_status()

        data = r.json()
        token = data.get("access_token")

        if not isinstance(token, str):
            raise RuntimeError("Schwab MD token missing")

        expires_in = int(data.get("expires_in", 1800))

        self._access_token = token
        self._expires_at = time.time() + expires_in - 30

        return token


if __name__ == "__main__":
    t = SchwabMarketDataOAuth().get_access_token()
    print("✅ Token OK (prefix):", t[:20])
