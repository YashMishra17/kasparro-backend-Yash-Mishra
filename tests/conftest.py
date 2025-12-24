import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from services.database import Base
from fastapi.testclient import TestClient
from api.main import app

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture(scope="session")
def engine():
    engine = create_async_engine(TEST_DB_URL, future=True, echo=False)
    async def init():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    import asyncio; asyncio.run(init())
    yield engine
    engine.dispose()

@pytest.fixture()
def db_session(engine, monkeypatch):
    TestingSessionLocal = sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)
    db = TestingSessionLocal()

    async def override_get_db():
        try:
            yield db
        finally:
            pass

    monkeypatch.setattr("services.database.get_db", override_get_db)
    yield db
    import asyncio; asyncio.run(db.rollback())
    asyncio.run(db.close())

@pytest.fixture()
def client(db_session):
    return TestClient(app)
