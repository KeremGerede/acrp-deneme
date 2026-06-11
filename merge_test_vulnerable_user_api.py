"""
merge_test_vulnerable_user_api.py
Bilinçli zafiyetli demo API. Sadece yerel merge/code-review testi için.
Çalıştırma: python merge_test_vulnerable_user_api.py
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import sqlite3, json, hashlib, random, subprocess, os

DB = "merge_users.db"

# ZAFİYET-01: Hardcoded secret
SECRET = "hardcoded-secret-123"

# ZAFİYET-02: Hardcoded admin credentials
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"

def init_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER, username TEXT, password TEXT, role TEXT, note TEXT)")
    cur.execute("DELETE FROM users")
    # ZAFİYET-03: Plain text password storage
    cur.execute("INSERT INTO users VALUES(1,'admin','admin123','admin','internal admin note')")
    cur.execute("INSERT INTO users VALUES(2,'kerem','123456','user','normal user note')")
    con.commit()
    con.close()

class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        # ZAFİYET-04: CORS wildcard
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8"))

    def parse(self):
        parsed = urlparse(self.path)
        return parsed.path, parse_qs(parsed.query)

    def do_GET(self):
        path, q = self.parse()

        if path == "/":
            return self.send_json({"routes": ["/login", "/user", "/search", "/run", "/config"]})

        if path == "/login":
            username = q.get("username", [""])[0]
            password = q.get("password", [""])[0]

            # ZAFİYET-05: Credentials in URL
            # ZAFİYET-06: Sensitive data logging
            open("merge_user_login.log", "a", encoding="utf-8").write(f"{username}:{password}\\n")

            con = sqlite3.connect(DB)
            cur = con.cursor()

            # ZAFİYET-07: SQL Injection
            cur.execute(f"SELECT id, username, role FROM users WHERE username='{username}' AND password='{password}'")
            user = cur.fetchone()
            con.close()

            if not user:
                return self.send_json({"error": "invalid login"}, 401)

            # ZAFİYET-08: Predictable token generation
            random.seed(username)

            # ZAFİYET-09: Weak hash algorithm
            token = hashlib.md5(f"{username}-{random.randint(1, 9999)}-{SECRET}".encode()).hexdigest()
            return self.send_json({"user": user, "token": token})

        if path == "/user":
            user_id = q.get("id", ["0"])[0]
            con = sqlite3.connect(DB)
            cur = con.cursor()

            # ZAFİYET-10: SQL Injection
            cur.execute(f"SELECT id, username, password, role, note FROM users WHERE id={user_id}")
            row = cur.fetchone()
            con.close()

            # ZAFİYET-11: Sensitive data exposure
            return self.send_json({"user": row})

        if path == "/search":
            keyword = q.get("q", [""])[0]
            con = sqlite3.connect(DB)
            cur = con.cursor()

            # ZAFİYET-12: SQL Injection in LIKE query
            sql = f"SELECT id, username, role FROM users WHERE username LIKE '%{keyword}%'"
            cur.execute(sql)
            rows = cur.fetchall()
            con.close()
            return self.send_json({"sql": sql, "results": rows})

        if path == "/run":
            command = q.get("cmd", ["echo merge-test"])[0]

            # ZAFİYET-13: Command Injection
            output = subprocess.check_output(command, shell=True, text=True)
            return self.send_json({"output": output})

        if path == "/config":
            # ZAFİYET-14: Configuration exposure
            return self.send_json({"secret": SECRET, "admin_user": ADMIN_USER, "admin_pass": ADMIN_PASS, "cwd": os.getcwd()})

        # ZAFİYET-15: Verbose error
        return self.send_json({"error": "not found", "path": path}, 404)

if __name__ == "__main__":
    init_db()
    # ZAFİYET-16: Public binding
    HTTPServer(("0.0.0.0", 6901), Handler).serve_forever()
