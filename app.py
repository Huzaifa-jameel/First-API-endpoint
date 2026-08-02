from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Query, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Import helper functions from database.py
from database import init_db, get_db_connection, format_task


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


# --- Pydantic Data Schema ---
class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool


# --- Read Endpoints ---

@app.get("/tasks", response_model=List[TaskResponse], status_code=status.HTTP_200_OK)
def get_all_tasks(
    search: Optional[str] = Query(None, description="Search term for title"),
    done: Optional[bool] = Query(None, description="Filter by completion status")
):
    """
    Stage 1: Fetch all tasks from SQLite.
    Includes stretch features: optional searching & filtering directly in SQL.
    """
    query = "SELECT id, title, done FROM tasks WHERE 1=1"
    params = []

    # Stretch Goal: Filter in database using LIKE
    if search:
        query += " AND title LIKE ?"
        params.append(f"%{search}%")

    # Stretch Goal: Filter by completed status
    if done is not None:
        query += " AND done = ?"
        params.append(1 if done else 0)

    query += " ORDER BY id ASC"

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()

    return [format_task(row) for row in rows]


@app.get("/tasks/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
def get_single_task(task_id: int):
    """
    Stage 1: Fetch a single task by ID using a parameterized query (?).
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Parameterized query with ? prevents SQL Injection
        cursor.execute("SELECT id, title, done FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()

    if row is None:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Task not found"}
        )

    return format_task(row)