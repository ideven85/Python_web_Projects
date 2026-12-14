import datetime

from fastapi import APIRouter
router = APIRouter(prefix="/controllers",tags=["controllers"])


from fastapi import Header, Response, FastAPI


@router.get("/agent")
def agent(user_agent: str = Header()):
    print(user_agent)
    return user_agent


@router.get("/header/{name}/{value}")
def headers(name: str, value: str, response: Response):
    response.headers[name].join(value)
    return response.headers


@router.get("/check")
def data():
    return datetime.datetime.now()
