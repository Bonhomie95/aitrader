import requests
from typing import Dict, Any
from apis.schwab.auth_md import SchwabMarketDataOAuth


class SchwabMarketData:
    def __init__(self) -> None:
        self.auth = SchwabMarketDataOAuth()

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.auth.get_access_token()}",
            "Accept": "application/json",
        }

    def get_daily_history(self, symbol: str, period: int = 30) -> Dict[str, Any]:
        url = "https://api.schwabapi.com/marketdata/v1/pricehistory"

        params = {
            "symbol": symbol,
            "periodType": "day",
            "period": int(period),
            "frequencyType": "daily",
            "frequency": 1,
        }

        r = requests.get(
            url,
            headers=self._headers(),
            params=params,
            timeout=15,
        )
        r.raise_for_status()
        return r.json()
