from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
import threading

from engine.queue import iniciar_worker
from payments.plans import verificar_limite
from engine.ai import gerar_roteiro

app = Flask(__name__)
app.secret_key = "videoia_saas_key"

# =========================
# DB
# =========================
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        plan TEXT DEFAULT 'free'
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        prompt TEXT,
        status TEXT,
        file TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# =========================
# LOGIN
# =========================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["user"] = request.form["username"]
        return redirect("/dashboard")
    return render_template("login.html")

# =========================
# DASHBOARD
# =========================
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM jobs WHERE user=? ORDER BY id DESC", (session["user"],))
    jobs = c.fetchall()

    conn.close()

    return render_template("dashboard.html", jobs=jobs)

# =========================
# GERAR VÍDEO
# =========================
@app.route("/generate", methods=["POST"])
def generate():
    if "user" not in session:
        return redirect("/")

    user = session["user"]
    prompt = request.form["prompt"]

    if not verificar_limite(user):
        return redirect("/pricing")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO jobs (user, prompt, status, file, created_at)
    VALUES (?, ?, 'pending', '', datetime('now'))
    """, (user, prompt))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

# =========================
# VIDEO
# =========================
@app.route("/video/<filename>")
def video(filename):
    return send_file(f"static/videos/{filename}")

# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# =========================
# START WORKER (RUNWAY ENGINE)
# =========================
iniciar_worker()

if __name__ == "__main__":
    app.run(debug=True)