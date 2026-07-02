import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.db import get_connection, get_db, init_db
from app.routers.produtos import router


@pytest.fixture
def conn():
    conexao = get_connection(":memory:")
    init_db(conexao)
    yield conexao
    conexao.close()


@pytest.fixture
def client(conn):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: conn
    return TestClient(app)
