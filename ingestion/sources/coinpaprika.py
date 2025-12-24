import httpx
from core.config import settings

async def fetch():
    async with httpx.AsyncClient() as client:
        url = "https://api.coinpaprika.com/v1/tickers"
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()
        for coin in data[:10]:
            yield {
                "coin_id": coin["id"],
                "symbol": coin["symbol"].upper(),
                "name": coin["name"],
                "price_usd": coin["quotes"]["USD"]["price"],
                "watermark": coin["last_updated"]
            }
