from contextlib import asynccontextmanager
from fastapi import FastAPI
import workflow

@asynccontextmanager
async def lifespan(app: FastAPI):
    workflow.init_db()
    yield

app = FastAPI(lifespan=lifespan)
