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


# --- Pydantic Data Schemas ---
class TaskCreate(BaseModel):
    title: str
    done: Optional[bool] = False


class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool


# --- Read Endpoints (from Stage 1) ---

@app.get("/tasks", response_model=List[TaskResponse], status_code=status.HTTP_200_OK)
def get_all_tasks(
    search: Optional[str] = Query(None, description="Search term for title"),
    done: Optional[bool] = Query(None, description="Filter by completion status")
):
    query = "SELECT id, title, done FROM tasks WHERE 1=1"
    params = []

    if search:
        query += " AND title LIKE ?"
        params.append(f"%{search}%")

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
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, done FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()

    if row is None:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Task not found"}
        )

    return format_task(row)


# --- Stage 2: Create Endpoint ---

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    """
    Stage 2: Inserts a new task into SQLite.
    Validates input and lets the database automatically generate the primary key ID.
    """
    # Validation: Empty or whitespace-only titles return 400
    if not task.title or task.title.strip() == "":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Title is required and cannot be empty"}
        )

    title_clean = task.title.strip()
    done_val = 1 if task.done else 0

    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Parameterized insert statement
        cursor.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (title_clean, done_val)
        )
        conn.commit()
        # Retrieve the auto-generated primary key ID assigned by SQLite
        new_id = cursor.lastrowid

    return {
        "id": new_id,
        "title": title_clean,
        "done": bool(done_val)
    }