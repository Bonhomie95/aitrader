from apis.schwab.schwab import SchwabClient  # adjust import if base class name differs


class SchwabQuotes(SchwabClient):
    def get_quote(self, symbol: str) -> dict:
        return self._get(
            "/marketdata/v1/quotes",
            params={"symbols": symbol},
        )
