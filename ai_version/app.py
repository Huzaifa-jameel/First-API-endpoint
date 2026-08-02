import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="AI Generated Task API")

DB_FILE = "ai_tasks.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        )
    """)
    # AI Flaw: Uses INSERT OR IGNORE / constant seeding without checking table count
    cursor.execute("INSERT OR IGNORE INTO tasks (id, title, done) VALUES (1, 'Task 1', 0)")
    cursor.execute("INSERT OR IGNORE INTO tasks (id, title, done) VALUES (2, 'Task 2', 1)")
    cursor.execute("INSERT OR IGNORE INTO tasks (id, title, done) VALUES (3, 'Task 3', 0)")
    conn.commit()
    conn.close()


init_db()


class TaskSchema(BaseModel):
    title: str
    done: Optional[bool] = False


@app.get("/tasks")
def get_tasks():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM tasks")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "title": r[1], "done": bool(r[2])} for r in rows]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()

    # AI Flaw: Uses standard FastAPI HTTPException detail format instead of {"error": "..."}
    if not row:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"id": row[0], "title": row[1], "done": bool(row[2])}


@app.post("/tasks", status_code=201)
def create_task(task: TaskSchema):
    if not task.title.strip():
        raise HTTPException(status_code=400, detail="Title required")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tasks (title, done) VALUES (?, ?)", (task.title, int(task.done)))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return {"id": new_id, "title": task.title, "done": task.done}


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskSchema):
    if not task.title.strip():
        raise HTTPException(status_code=400, detail="Title required")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET title = ?, done = ? WHERE id = ?", (task.title, int(task.done), task_id))
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    conn.close()
    return {"id": task_id, "title": task.title, "done": task.done}


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    conn.close()
    return None