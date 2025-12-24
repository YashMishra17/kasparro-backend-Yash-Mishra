from fastapi import APIRouter, Depends
from services.database import get_db
from core.models import ETLCheckpoint
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/")
async def get_etl_stats(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ETLCheckpoint))
    checkpoints = result.scalars().all()
    return [
        {
            "source": cp.source,
            "watermark": cp.watermark,
            "last_run_ts": cp.last_run_ts,
            "records_processed": cp.records_processed,
            "status": cp.status,
        }
        for cp in checkpoints
    ]
