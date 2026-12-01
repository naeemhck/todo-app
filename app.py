"""Simple todo app for the Jenkins Docker practice task.

Uses only the Python standard library so the Docker image stays small
and needs no pip installs. Serves on port 8000.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

TODOS = ["Learn Docker", "Learn Jenkins"]


def render():
    items = "".join(f"<li>{t}</li>" for t in TODOS)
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
            TODOS.append(todo)
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
