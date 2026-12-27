
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# Database connection
# Database connection
def get_db_connection():
    db_path = os.getenv("DATABASE_PATH", "tasks.db")

    db_directory = os.path.dirname(db_path)

    if db_directory:
        os.makedirs(db_directory, exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    return conn

# Create database and table

def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    # Check existing database columns
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
    ]

    # Add priority column if missing
    if "priority" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN priority TEXT DEFAULT 'Medium'
        """)

    # Add due_date column if missing
    if "due_date" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN due_date TEXT
        """)

    conn.commit()
    conn.close()


# Home page

@app.route("/")
def home():

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "all")

    conn = get_db_connection()

    query = "SELECT * FROM tasks WHERE title LIKE ?"
    params = [f"%{search}%"]

    if status == "completed":
        query += " AND completed = 1"

    elif status == "pending":
        query += " AND completed = 0"

    query += " ORDER BY id DESC"

    tasks = conn.execute(query, params).fetchall()

    # Dashboard statistics
    all_tasks = conn.execute(
        "SELECT * FROM tasks"
    ).fetchall()

    conn.close()

    total = len(all_tasks)
    completed = sum(task["completed"] for task in all_tasks)
    pending = total - completed

    return render_template(
        "index.html",
        tasks=tasks,
        total=total,
        completed=completed,
        pending=pending,
        search=search,
        status=status
    )



# Add a new task

@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "Medium")
    due_date = request.form.get("due_date", "")

    if title and priority in ["Low", "Medium", "High"]:
        conn = get_db_connection()

        conn.execute(
            """INSERT INTO tasks (title, priority, due_date)
               VALUES (?, ?, ?)""",
            (title, priority, due_date or None)
        )

        conn.commit()
        conn.close()

    return redirect(url_for("home"))



# Mark task as completed
@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    conn = get_db_connection()

    conn.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# Delete a task
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))





# Edit an existing task
@app.route("/edit/<int:task_id>", methods=["POST"])
def edit_task(task_id):

    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "Medium")
    due_date = request.form.get("due_date", "")

    if title and priority in ["Low", "Medium", "High"]:

        conn = get_db_connection()

        conn.execute(
            """
            UPDATE tasks
            SET title = ?, priority = ?, due_date = ?
            WHERE id = ?
            """,
            (title, priority, due_date or None, task_id)
        )

        conn.commit()
        conn.close()

    return redirect(url_for("home"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)