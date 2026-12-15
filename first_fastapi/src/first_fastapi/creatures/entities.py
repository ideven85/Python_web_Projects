from datetime import datetime, UTC

from pydantic import BaseModel
from sqlalchemy.orm import DeclarativeBase, MappedColumn,mapped_column,Mapped


class Base(DeclarativeBase):
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    created_at:Mapped[datetime]=mapped_column(default=datetime.now(UTC))
    updated_at:Mapped[datetime]=mapped_column(default=datetime.now(UTC),onupdate=datetime.now(UTC))




class Creature(Base):
    __tablename__ = 'creatures'
    name: str
    country:str
    area: str
    description: str
    aka: str


class User(Base):
    name:str
    password:str