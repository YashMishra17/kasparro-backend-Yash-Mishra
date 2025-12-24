import csv
import asyncio

async def fetch():
    with open("data/sample_coins.csv") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield {
                "coin_id": row["coin_id"],
                "symbol": row["symbol"],
                "name": row["name"],
                "price_usd": float(row["price_usd"]),
                "watermark": row.get("last_updated", "")
            }
