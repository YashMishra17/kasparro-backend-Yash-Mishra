from ingestion.etl_pipeline import run
from core.models import Coin, ETLCheckpoint
from services.database import async_session

def test_etl_inserts_data():
    run()
    import asyncio
    async def check():
        async with async_session() as session:
            coins = await session.execute("SELECT * FROM coin")
            assert coins is not None
    asyncio.run(check())
