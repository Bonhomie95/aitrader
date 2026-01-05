import requests
from typing import Dict, Any
from apis.schwab.auth import SchwabAuth
from config.settings import settings

class SchwabMarketData:
    def __init__(self):
        self.auth = SchwabAuth()

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.auth.get_token()}",
            "Accept": "application/json",
        }

    def get_daily_history(
        self,
        symbol: str,
        period: int = 30
    ) -> Dict[str, Any]:
        """
        Fetch daily OHLCV candles
        """
        url = f"{settings.SCHWAB_BASE_URL}/marketdata/v1/pricehistory"

        params = {
            "symbol": symbol,
            "periodType": "day",
            "period": period,
            "frequencyType": "daily",
            "frequency": 1,
        }

        r = requests.get(
            url,
            headers=self._headers(),
            params=params,
            timeout=10,
        )
        r.raise_for_status()
        return r.json()
