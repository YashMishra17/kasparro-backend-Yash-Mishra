import asyncio
from ingestion.sources import coingecko, coinpaprika, csv_source
from ingestion.checkpoints import upsert_checkpoint
from services.database import async_session
from core.metrics import etl_runs_total
from core.models import Coin
from sqlalchemy.ext.asyncio import AsyncSession

async def run_source(fetch_func, source_name: str):
    async with async_session() as session:
        records_processed = 0
        try:
            async for coin in fetch_func():
                obj = await session.get(Coin, coin["coin_id"])
                if obj:
                    for k, v in coin.items():
                        setattr(obj, k, v)
                else:
                    session.add(Coin(**coin))
                records_processed += 1
            await session.commit()
            await upsert_checkpoint(session, source_name, records_processed, "success")
        except Exception:
            await upsert_checkpoint(session, source_name, records_processed, "failed")
            raise

async def main():
    etl_runs_total.inc()
    await asyncio.gather(
        run_source(coingecko.fetch, "coingecko"),
        run_source(coinpaprika.fetch, "coinpaprika"),
        run_source(csv_source.fetch, "csv")
    )

def run():
    asyncio.run(main())

if __name__ == "__main__":
    run()
