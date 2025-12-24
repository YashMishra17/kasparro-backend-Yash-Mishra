from datetime import datetime
from core.models import ETLCheckpoint

async def upsert_checkpoint(session, source: str, records_processed: int, status: str):
    cp = await session.get(ETLCheckpoint, source)
    if not cp:
        cp = ETLCheckpoint(
            source=source,
            watermark=str(datetime.utcnow()),
            last_run_ts=datetime.utcnow(),
            records_processed=records_processed,
            status=status
        )
        session.add(cp)
    else:
        cp.last_run_ts = datetime.utcnow()
        cp.records_processed = records_processed
        cp.status = status
    await session.commit()
