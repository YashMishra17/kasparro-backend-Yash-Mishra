from fastapi import FastAPI
from api.routers import data, stats
from core.metrics import setup_metrics
from core.logging import setup_logging
import uvicorn

app = FastAPI(title="Kasparro Backend ETL System")

# Include routers
app.include_router(data.router)
app.include_router(stats.router)

# Setup metrics
setup_metrics(app)

# Setup structured logging
setup_logging(app)


@app.get("/health")
async def health():
    """
    Returns overall system health.
    """
    from services.database import test_connection
    db_ok = await test_connection()
    return {"status": "ok" if db_ok else "error", "database": db_ok}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
