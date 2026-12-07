"""Todo app backed by MySQL.

Connection is read from environment variables:
MYSQL_HOST (default todo-db), MYSQL_USER (default root),
MYSQL_PASSWORD, MYSQL_DATABASE (default todos).
Serves on port 8000.
"""
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host=os.environ.get("MYSQL_HOST", "todo-db"),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", ""),
        database=os.environ.get("MYSQL_DATABASE", "todos"),
    )


def init_db():
    for attempt in range(10):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS todos "
                "(id INT AUTO_INCREMENT PRIMARY KEY, text VARCHAR(255))"
            )
            conn.commit()
            cursor.close()
            conn.close()
            return
        except Exception:
            if attempt == 9:
                raise
            time.sleep(2)


def get_todos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT text FROM todos ORDER BY id")
    todos = [row[0] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return todos


def add_todo(todo):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO todos (text) VALUES (%s)", (todo,))
    conn.commit()
    cursor.close()
    conn.close()


def render():
    items = "".join(f"<li>{t}</li>" for t in get_todos())
    return f"""<!DOCTYPE html>
<html>
<head><title>Todo App</title></head>
<body>
<h1>Todo App</h1>
<ul>{items}</ul>
<form method="POST" action="/add">
<input name="todo" placeholder="New todo">
<button type="submit">Add</button>
</form>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render().encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = parse_qs(self.rfile.read(length).decode())
        todo = data.get("todo", [""])[0].strip()
        if todo:
            add_todo(todo)
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


if __name__ == "__main__":
    init_db()
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
