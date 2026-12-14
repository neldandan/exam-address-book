from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import addresses
from app.core.logging import setup_logging
from app.db.session import Base, engine

setup_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(addresses.router)
