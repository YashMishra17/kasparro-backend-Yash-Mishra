from pydantic import BaseModel

class CoinOut(BaseModel):
    coin_id: str
    symbol: str
    name: str
    price_usd: float

    class Config:
        orm_mode = True
