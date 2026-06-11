"""
merge_test_vulnerable_report_api.py

Merge/code-review testi için bilinçli zafiyetli rapor API dosyası.
Gerçek ortamda veya public sunucuda çalıştırmayın.

Çalıştırma:
    python merge_test_vulnerable_report_api.py

Tarayıcı:
    http://localhost:6801
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import sqlite3
import json
import os
import hashlib
import random
import subprocess
import pickle

DB_NAME = "merge_test_reports.db"
REPORT_DIR = "merge_reports"

# ZAFİYET-01: Hardcoded secret
APP_SECRET = "report-api-hardcoded-secret"

# ZAFİYET-02: Hardcoded admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def init_db():
    os.makedirs(REPORT_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY,
            owner TEXT,
            title TEXT,
            content TEXT,
            private_note TEXT
        )
    """)

    cur.execute("DELETE FROM reports")

    cur.execute("INSERT INTO reports VALUES (1, 'kerem', 'Sprint Report', 'All tasks passed', 'internal manager note')")
    cur.execute("INSERT INTO reports VALUES (2, 'admin', 'Security Report', 'Sensitive details', 'admin-only note')")

    conn.commit()
    conn.close()


class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")

        # ZAFİYET-03: CORS wildcard
        self.send_header("Access-Control-Allow-Origin", "*")

        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8"))

    def send_html(self, html, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def parse(self):
        parsed = urlparse(self.path)
        return parsed.path, parse_qs(parsed.query)

    def body(self):
        length = int(self.headers.get("Content-Length", "0"))

        # ZAFİYET-04: Request size limit yok
        return self.rfile.read(length)

    def do_GET(self):
        path, query = self.parse()

        if path == "/":
            return self.send_json({
                "message": "Merge Test Vulnerable Report API",
                "routes": ["/login", "/report", "/search", "/render", "/export", "/download", "/run", "/config"]
            })

        if path == "/login":
            username = query.get("username", [""])[0]
            password = query.get("password", [""])[0]

            # ZAFİYET-05: Credentials in URL
            # ZAFİYET-06: Sensitive data logging
            with open("report_login.log", "a", encoding="utf-8") as log_file:
                log_file.write(f"username={username}, password={password}\n")

            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                # ZAFİYET-07: Predictable token generation
                random.seed(username)

                # ZAFİYET-08: Weak hash algorithm
                token = hashlib.md5(f"{username}-{random.randint(1000,9999)}-{APP_SECRET}".encode()).hexdigest()
                return self.send_json({"status": "success", "token": token})

            return self.send_json({"error": "Invalid credentials"}, 401)

        if path == "/report":
            report_id = query.get("id", ["0"])[0]

            conn = sqlite3.connect(DB_NAME)
            cur = conn.cursor()

            # ZAFİYET-09: SQL Injection
            cur.execute(f"SELECT id, owner, title, content, private_note FROM reports WHERE id={report_id}")
            row = cur.fetchone()
            conn.close()

            if not row:
                return self.send_json({"error": "Report not found"}, 404)

            # ZAFİYET-10: IDOR / Broken Access Control
            # ZAFİYET-11: Sensitive internal note exposure
            return self.send_json({
                "id": row[0],
                "owner": row[1],
                "title": row[2],
                "content": row[3],
                "private_note": row[4]
            })

        if path == "/search":
            keyword = query.get("q", [""])[0]

            conn = sqlite3.connect(DB_NAME)
            cur = conn.cursor()

            # ZAFİYET-12: SQL Injection in LIKE query
            sql = f"SELECT id, owner, title FROM reports WHERE title LIKE '%{keyword}%' OR content LIKE '%{keyword}%'"
            cur.execute(sql)
            rows = cur.fetchall()
            conn.close()

            return self.send_json({"sql": sql, "results": rows})

        if path == "/render":
            title = query.get("title", ["Report"])[0]
            content = query.get("content", [""])[0]

            # ZAFİYET-13: Reflected XSS
            return self.send_html(f"<html><body><h1>{title}</h1><div>{content}</div></body></html>")

        if path == "/export":
            file_name = query.get("file", ["reports.json"])[0]

            conn = sqlite3.connect(DB_NAME)
            cur = conn.cursor()
            cur.execute("SELECT id, owner, title, content, private_note FROM reports")
            rows = cur.fetchall()
            conn.close()

            # ZAFİYET-14: Path Traversal / Arbitrary file write
            output_path = os.path.join(REPORT_DIR, file_name)

            with open(output_path, "w", encoding="utf-8") as file:
                json.dump(rows, file, indent=2, ensure_ascii=False)

            return self.send_json({"status": "exported", "path": output_path})

        if path == "/download":
            file_name = query.get("file", [""])[0]

            # ZAFİYET-15: Path Traversal / Arbitrary file read
            file_path = os.path.join(REPORT_DIR, file_name)

            if not os.path.exists(file_path):
                return self.send_json({"error": "File not found", "attempted_path": os.path.abspath(file_path)}, 404)

            with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
                return self.send_json({"file": file_path, "content": file.read()})

        if path == "/run":
            command = query.get("cmd", ["echo report"])[0]

            # ZAFİYET-16: Command Injection
            output = subprocess.check_output(command, shell=True, text=True)
            return self.send_json({"command": command, "output": output})

        if path == "/config":
            # ZAFİYET-17: Configuration exposure
            return self.send_json({
                "app_secret": APP_SECRET,
                "admin_username": ADMIN_USERNAME,
                "admin_password": ADMIN_PASSWORD,
                "db_name": DB_NAME,
                "cwd": os.getcwd()
            })

        # ZAFİYET-18: Verbose error
        return self.send_json({"error": "Route not found", "path": path}, 404)

    def do_POST(self):
        path, _ = self.parse()

        if path == "/import":
            # ZAFİYET-19: Insecure deserialization
            data = pickle.loads(self.body())
            return self.send_json({"status": "imported", "data": str(data)})

        return self.send_json({"error": "Route not found"}, 404)


if __name__ == "__main__":
    init_db()

    # ZAFİYET-20: Public binding
    HTTPServer(("0.0.0.0", 6801), Handler).serve_forever()
