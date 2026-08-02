from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Query, status
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

# Import helper functions from database.py
from database import init_db, get_db_connection, format_task


@asynccontextmanager
async def lifespan(app: FastAPI):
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


class TaskUpdate(BaseModel):
    title: str
    done: bool


class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool


# --- Read Endpoints (Stage 1) ---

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


# --- Create Endpoint (Stage 2) ---

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    if not task.title or task.title.strip() == "":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Title is required and cannot be empty"}
        )

    title_clean = task.title.strip()
    done_val = 1 if task.done else 0

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (title_clean, done_val)
        )
        conn.commit()
        new_id = cursor.lastrowid

    return {
        "id": new_id,
        "title": title_clean,
        "done": bool(done_val)
    }


# --- Stage 3: Update and Delete Endpoints ---

@app.put("/tasks/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
def update_task(task_id: int, task: TaskUpdate):
    """
    Stage 3: Update an existing task in SQLite.
    Returns 400 for empty title, 404 if ID doesn't exist.
    """
    if not task.title or task.title.strip() == "":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Title is required and cannot be empty"}
        )

    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Check if task exists first
        cursor.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
        if cursor.fetchone() is None:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"error": "Task not found"}
            )

        title_clean = task.title.strip()
        done_val = 1 if task.done else 0

        # Run UPDATE SQL query
        cursor.execute(
            "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
            (title_clean, done_val, task_id)
        )
        conn.commit()

    return {
        "id": task_id,
        "title": title_clean,
        "done": bool(done_val)
    }


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    """
    Stage 3: Delete a task from SQLite.
    Returns 404 if ID doesn't exist, or 204 No Content on success.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Check if task exists first
        cursor.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
        if cursor.fetchone() is None:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"error": "Task not found"}
            )

        # Run DELETE SQL query
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)