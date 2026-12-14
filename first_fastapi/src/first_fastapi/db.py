from sqlmodel import create_engine, Session
import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine
load_dotenv()
from creatures.entities import Base
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database.db")
# DATABASE_URL = "postgresql+psycopg://deven:728000@localhost:5432/shopping_cart"

# print(DATABASE_URL)
# input(f"{DATABASE_URL=}")
engine = create_async_engine(DATABASE_URL,echo=True)


async def init_db():
    # with Session(engine) as session:
    #     yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
