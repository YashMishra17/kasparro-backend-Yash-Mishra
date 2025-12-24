import httpx
import asyncio
from core.config import settings

async def fetch():
    async with httpx.AsyncClient() as client:
        url = f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd"
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()
        for coin in data[:10]:
            yield {
                "coin_id": coin["id"],
                "symbol": coin["symbol"].upper(),
                "name": coin["name"],
                "price_usd": coin["current_price"],
                "watermark": coin["last_updated"]
            }
