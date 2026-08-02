from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs database table creation & seeding on app startup
    init_db()
    yield


app = FastAPI(
    title="SQLite Task Management API",
    version="2.0.0",
    lifespan=lifespan
)


@app.get("/")
def read_root():
    return {"message": "API is running and database initialized!"}