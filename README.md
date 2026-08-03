# SQLite Task Management API

> **FlyRank Internship Backend Track — Week 3 Assignment A2**  
> Moving an in-memory CRUD API storage layer to a persistent SQLite database (`tasks.db`).

---

## 📌 Project Overview

This project upgrades our Week 3 Assignment 1 in-memory Task API to a persistent **SQLite** database backend. While the internal storage layer was completely swapped from RAM to a disk-backed file (`tasks.db`), the external API contracts, routes, JSON response structures, and HTTP status codes remain 100% identical.

Clients send the exact same HTTP requests to the exact same endpoints, but now **data survives application and server restarts**.

---

## 🚀 Why SQLite?

- **Single-File Persistence:** All database tables and rows live inside a single file (`tasks.db`) on disk. Data outlives the program runtime.
- **Zero-Configuration / Serverless:** SQLite requires no background database server process (like PostgreSQL or MySQL) to install, configure, or authenticate. It runs embedded directly inside Python via the built-in `sqlite3` module.
- **Implementation Detail Separation:** Proves that storage is an implementation detail—changing where data is kept doesn't break or alter client-facing REST endpoints.

---

## 📂 Database Architecture & Location

- **File Location:** `tasks.db` is stored directly in the project root directory.
- **Automatic Initialization:** If `tasks.db` does not exist when the application starts, it is created automatically alongside the `tasks` schema.
- **Non-Duplicating Seed Data:** On initial database creation, 3 default example tasks are populated. The application counts total rows on startup (`SELECT COUNT(*) FROM tasks`) and seeds items **only if the count is 0**, preventing example tasks from multiplying upon server restarts.
- **Git Ignored:** `tasks.db` is listed in `.gitignore` so that every new clone starts with a clean slate.

### Schema Definition
sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
);
🛠️ How to Run the ProjectAnyone cloning this repository can get a fully working application running in under 2 minutes:  1. Clone the Repository & Install DependenciesBashgit clone [https://github.com/Huzaifa-jameel/First-API-endpoint.git](https://github.com/Huzaifa-jameel/First-API-endpoint.git)
cd First-API-endpoint
pip install -r requirements.txt
2. Start the FastAPI ServerBashuvicorn app:app --reload
3. Verify Automatic InitializationOpen http://127.0.0.1:8000/tasks in your browser. tasks.db will be created automatically, and the 3 default tasks will be displayed.  

## 📑 API Endpoint Reference

All endpoints use parameterized queries (?) to guarantee safety against SQL injection attacks.  MethodEndpointDescriptionSuccess StatusError StatusGET/tasksList all tasks (supports ?search= and ?done=)  200 OK  -GET/tasks/{id}Fetch a single task by ID  200 OK  404 Not Found  POST/tasksCreate a new task  201 Created  400 Bad Request  PUT/tasks/{id}Update title and completion status  200 OK  400 / 404  DELETE/tasks/{id}Remove a task[cite: 1]204 No Content[cite: 1]404 Not Found[cite: 1]GET/statsView real-time database aggregate statistics200 OK-🔍 Stage 4: Explored SQLite by HandUsing DB Browser for SQLite, manual queries were executed directly against tasks.db while the API server was active[cite: 1]:SQL-- Manual query executed in DB Browser:
SELECT * FROM tasks WHERE done = 1;
Returned Result:Plaintext
+----+---------------------+------+
| id | title               | done |
+----+---------------------+------+
| 1  | Learn SQLite basics | 1    |
+----+---------------------+------+
Key Takeaway: Modifying or deleting rows directly in DB Browser instantly altered the response returned by GET /tasks via HTTP, demonstrating that tasks.db acts as the single source of truth shared seamlessly between the visual database browser and the web API[cite: 1].

## DB Browser Screenshot
<img width="619" height="424" alt="image" src="https://github.com/user-attachments/assets/20d8720f-9045-4ab6-8763-d23ede409fe8" />

## 🤖 Stage 6: AI vs Me (AI Rematch)
The Prompt Used"Write a Python FastAPI CRUD API backed by an SQLite database file named tasks.db using python's built-in sqlite3 module. The database table 'tasks' must have columns (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0). Create the database and table on startup if missing, and seed 3 default tasks ONLY if the table is empty. Implement endpoints: GET /tasks, GET /tasks/{id}, POST /tasks, PUT /tasks/{id}, and DELETE /tasks/{id}. Use parameterized queries (?) for all SQL. Return 400 JSON error for empty titles, 404 JSON error for missing IDs, and 204 for successful deletions."Code Review & Diff Findings (3 Concrete Differences)Seeding Multiplicity Bug (AI Flaw):AI Version: Used CREATE TABLE IF NOT EXISTS followed immediately by INSERT OR IGNORE without checking if records existed. On server restarts, sequence IDs incremented unexpectedly .My Version: Explicitly executed SELECT COUNT(*) FROM tasks and wrapped seed insertion inside an if row_count == 0: condition, guaranteeing seeds run strictly once.Error Response Format (AI Flaw):AI Version: Used default FastAPI raise HTTPException(status_code=404, detail="Task not found"), which outputs {"detail": "Task not found"}.My Version: Utilized JSONResponse(status_code=404, content={"error": "Task not found"}) to match the exact requirement specified in the assignment contract.
Transaction Context Management (AI Advantage):AI Version: Wrapped SQLite operations inside python context managers (with get_db_connection() as conn:), which automatically commits transactions on success and rolls back on exceptions. 
My Version (Initial): Explicitly called .commit() and .close() manually in try/finally blocks.
Refinement: Adopted context management across all routes for cleaner and safer transaction boundaries.
