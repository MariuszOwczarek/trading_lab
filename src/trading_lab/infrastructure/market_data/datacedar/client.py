from trading_lab.infrastructure.http_client.client import HTTPClient
from trading_lab.infrastructure.market_data.datacedar.mapper import DataCedarMapper
from trading_lab.domain.models.candle import Candle

class DataCedarClient:
    BASE_URL = "https://api.datacedar.com/v3/stocks"

    def __init__(self, api_key: str, http_client: HTTPClient, mapper: DataCedarMapper):

        self.http_client = http_client
        self.mapper = mapper
        self.headers = {"Authorization": f"Bearer {api_key}"}

    def get_bars(self, symbol: str, timeframe: str) -> list[Candle]:
        url = f"{self.BASE_URL}/{symbol}/bars"
        params = {
            "timeframe": timeframe,
            "order": "desc",
            "limit": 500
        }

        response= self.http_client.get(
            url,
            params=params,
            headers=self.headers
        )

        json_data = response.json()

        candles = self.mapper.map_to_candles(json_data)

        return candles
    

    def get_bars_range(self, symbol: str, timeframe: str):
        url = f"{self.BASE_URL}/{symbol}/bars/range"
        params = {
            "timeframe": timeframe,
        }

        return self.http_client.get(
            url,
            params=params,
            headers=self.headers
        )