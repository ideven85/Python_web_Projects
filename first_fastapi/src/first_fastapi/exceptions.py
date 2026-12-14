import pytest
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
import json

def test_json_dump(data):
    with pytest.raises(Exception):
        _ = json.dumps(data)

def test_encoder(data): # to inject as dependency
    try:
        json.dumps(data)
    except Exception as e:
        raise HTTPException(status_code=500,detail="Error parsing data")
    # out = jsonable_encoder(data)
    # assert out
    # json_out = json.dumps(data)
    # assert json_out

