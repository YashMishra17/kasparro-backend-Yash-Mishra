from fastapi import APIRouter, Query, Depends
from services.database import get_db
from services.schemas import CoinOut
from core.models import Coin
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

router = APIRouter(prefix="/data", tags=["data"])


@router.get("/", response_model=list[CoinOut])
async def get_data(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    symbol: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Coin)
    if symbol:
        query = query.where(Coin.symbol.ilike(symbol))
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    coins = result.scalars().all()
    return coins
