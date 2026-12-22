import os, sqlite3, secrets
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-before-deployment")
DB = os.environ.get("DATABASE_PATH", "vantex.db")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, balance REAL NOT NULL DEFAULT 10000
        )""")

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

@app.route("/")
def home():
    return redirect(url_for("dashboard")) if "user_id" in session else render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or len(password) < 8:
            flash("Enter an email and a password of at least 8 characters.")
        else:
            try:
                with db() as con:
                    cur = con.execute("INSERT INTO users(email,password_hash) VALUES (?,?)",
                                      (email, generate_password_hash(password)))
                    session["user_id"] = cur.lastrowid
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError:
                flash("That email is already registered.")
    return render_template("auth.html", mode="Create account")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?",
                               (request.form.get("email", "").strip().lower(),)).fetchone()
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.")
    return render_template("auth.html", mode="Log in")

@app.route("/dashboard")
@login_required
def dashboard():
    with db() as con:
        user = con.execute("SELECT email,balance FROM users WHERE id=?", (session["user_id"],)).fetchone()
    return render_template("dashboard.html", user=user)

@app.route("/practice", methods=["POST"])
@login_required
def practice():
    # Practice-only placeholder. No real funds, market feed, or cash payouts.
    import random
    result = random.choice(["UP", "DOWN"])
    flash(f"Practice round result: {result}. This is a simulated outcome.")
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
