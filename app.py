from flask import Flask, request, jsonify
import bcrypt
import secrets
import time
import sqlite3

app = Flask(__name__)
SESSION_TTL = 60*60  # 1 hour

# ---------------------------
# Database helpers
# ---------------------------

def get_db_connection():
    conn = sqlite3.connect("observability.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------------------
# Auth Endpoints (Persistent in DB)
# ---------------------------

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"ok": False, "error": "Username and password required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password_hash TEXT)")
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    if cursor.fetchone():
        conn.close()
        return jsonify({"ok": False, "error": "User already exists"}), 400

    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, pw_hash))
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "message": "User registered successfully"})

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        return jsonify({"ok": False, "error": "User does not exist"}), 400

    if not bcrypt.checkpw(password.encode(), user["password_hash"]):
        return jsonify({"ok": False, "error": "Invalid password"}), 400

    token = secrets.token_urlsafe(32)
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, username TEXT, expires_at REAL)")
    expires_at = time.time() + SESSION_TTL
    cursor.execute("INSERT INTO sessions (token, username, expires_at) VALUES (?, ?, ?)", (token, username, expires_at))
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "token": token})

@app.route("/validate-session", methods=["POST"])
def validate_session():
    data = request.json
    token = data.get("token")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sessions WHERE token=?", (token,))
    session = cursor.fetchone()
    conn.close()

    if not session:
        return jsonify({"ok": False, "error": "Invalid token"}), 400
    if session["expires_at"] < time.time():
        return jsonify({"ok": False, "error": "Token expired"}), 400

    return jsonify({"ok": True, "user": session["username"]})

# ---------------------------
# Summary Endpoint
# ---------------------------

def token_required(func):
    def wrapper(*args, **kwargs):
        data = request.json
        token = data.get("token")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sessions WHERE token=?", (token,))
        session = cursor.fetchone()
        conn.close()

        if not session:
            return jsonify({"ok": False, "error": "Invalid token"}), 400
        if session["expires_at"] < time.time():
            return jsonify({"ok": False, "error": "Token expired"}), 400

        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@app.route("/summary", methods=["POST"])
@token_required
def summary():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Total alerts
    cursor.execute("SELECT COUNT(*) FROM alerts")
    total_alerts = cursor.fetchone()[0]

    # Breakdown by type
    cursor.execute("SELECT type, COUNT(*) FROM alerts GROUP BY type")
    breakdown = {row[0]: row[1] for row in cursor.fetchall()}

    # Last 5 alert timestamps
    cursor.execute("SELECT timestamp, type, value FROM alerts ORDER BY timestamp DESC LIMIT 5")
    last_alerts = [{"timestamp": row[0], "type": row[1], "value": row[2]} for row in cursor.fetchall()]

    # Average of last 10 metrics
    cursor.execute("SELECT cpu, memory FROM metrics ORDER BY timestamp DESC LIMIT 10")
    rows = cursor.fetchall()
    avg_cpu = sum(row[0] for row in rows)/len(rows) if rows else 0
    avg_mem = sum(row[1] for row in rows)/len(rows) if rows else 0

    conn.close()

    return jsonify({
        "ok": True,
        "total_alerts": total_alerts,
        "breakdown": breakdown,
        "last_alerts": last_alerts,
        "avg_last_10_metrics": {"cpu": avg_cpu, "memory": avg_mem}
    })

# ---------------------------
# Run Flask server
# ---------------------------

if __name__ == "__main__":
    app.run(debug=True)
