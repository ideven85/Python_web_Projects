import asyncio
import time
from typing import List

import sqlmodel
from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import Session, select
from db import get_session
from entities import Item, ItemCreate, ItemResponse
from fastapi.responses import RedirectResponse
import services
from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException, Cookie
from sqlmodel import SQLModel
from db import engine,init_db
import entities  # CRITICAL: Must be imported so SQLModel registers your table=True classes
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Query
from dotenv import load_dotenv
import controllers
# from services import *
from controllers import agent,headers
load_dotenv()


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Runs once when FastAPI starts up: creates all missing tables & sequences
    await init_db()

    yield
    await engine.dispose()
    # Optional cleanup code when FastAPI shuts down


app = FastAPI(lifespan=lifespan)

app.include_router(controllers.router)
origins = ["http://localhost:5173", "localhost:5173"]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"data": "Welcome Guest"}




@app.get("/hi")
async def greet(who):
    await asyncio.sleep(1)
    return f"Knock knock, nice to meet you {who}"
#
#
# @app.post("/items", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
# def create_or_update_item(item: ItemCreate, session: Session = Depends(get_session)):
#     if session.exec(select(Item).where(Item.name == item.name)).first():
#         raise HTTPException(status_code=400, detail="Item already exists")
#     db_item = Item.model_validate(item)
#     session.add(db_item)
#     session.commit()
#     session.refresh(db_item)
#     return db_item
#
#
# @app.get("/items", response_model=List[ItemResponse])
# def get_all_items(
#     offset: int = 0,
#     limit: int = Query(default=100, le=100),
#     session: Session = Depends(get_session),
# ):
#     items = session.exec(select(Item).offset(offset).limit(limit)).all()
#     return items
#
#
# @app.get("/items/{item_id}", response_model=ItemResponse)
# def get_an_item(item_id: int, session: Session = Depends(get_session)):
#     item = session.get(Item, item_id)
#     if not item:
#         raise HTTPException(status_code=404, detail="Item not found")
#     return item
