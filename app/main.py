from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import get_connection, init_db
from app.routers.produtos import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    conn = get_connection()
    init_db(conn)
    conn.close()
    yield


app = FastAPI(title="Catálogo de Produtos", lifespan=lifespan)
app.include_router(router)
