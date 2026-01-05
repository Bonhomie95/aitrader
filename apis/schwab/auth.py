import time
import requests
from typing import Optional


class SchwabOAuth:
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        refresh_token: str,
        base_url: str = "https://api.schwabapi.com",
    ) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.refresh_token = refresh_token
        self.base_url = base_url

        self.access_token: Optional[str] = None
        self.expires_at: float = 0.0

    def _valid(self) -> bool:
        return (
            self.access_token is not None
            and time.time() < self.expires_at
        )

    def get_access_token(self) -> str:
        if self._valid():
            return self.access_token  # type: ignore

        url = f"{self.base_url}/v1/oauth/token"

        payload = {
            "grant_type": "refresh_token",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": self.refresh_token,
            "redirect_uri": self.redirect_uri,
        }

        r = requests.post(url, data=payload, timeout=15)
        r.raise_for_status()
        data = r.json()

        token = data.get("access_token")
        if not isinstance(token, str):
            raise RuntimeError("Failed to refresh Schwab access token")

        self.access_token = token
        self.expires_at = time.time() + int(data.get("expires_in", 1800))
        return self.access_token
