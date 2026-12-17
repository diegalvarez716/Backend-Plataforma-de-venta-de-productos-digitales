from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
DATABASE_URL = (
    "postgresql+asyncpg://postgres:30983861@localhost:5432/Sistemas_de_ventas"
)

engine = create_async_engine(DATABASE_URL, echo=True)

SessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)

async def get_db():
  async with SessionLocal() as session:
    yield session