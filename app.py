from flask import Flask, render_template, request, redirect, session
import sqlite3
import re

app = Flask(__name__)
app.secret_key = "student_testing_secret"

def get_db():
    return sqlite3.connect("database.db")

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return redirect("/register")

@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]

        if not name or not email or not password:
            message = "All fields are required!"

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            message = "Enter a valid email address!"

        elif len(password) < 6:
            message = "Password must contain at least 6 characters!"

        else:
            try:
                conn = get_db()
                conn.execute(
                    "INSERT INTO students (name,email,password) VALUES (?,?,?)",
                    (name, email, password)
                )
                conn.commit()
                conn.close()
                return redirect("/login")

            except sqlite3.IntegrityError:
                message = "Email already registered!"

    return render_template("register.html", message=message)

@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]

        conn = get_db()
        student = conn.execute(
            "SELECT * FROM students WHERE email=? AND password=?",
            (email, password)
        ).fetchone()
        conn.close()

        if student:
            session["student"] = student[1]
            return redirect("/dashboard")
        else:
            message = "Invalid email or password!"

    return render_template("login.html", message=message)

@app.route("/dashboard")
def dashboard():
    if "student" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        name=session["student"]
    )

@app.route("/logout")
def logout():
    session.pop("student", None)
    return redirect("/login")

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
