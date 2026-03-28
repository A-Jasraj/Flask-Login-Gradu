#from flask import Flask, render_template, request, redirect
#app = Flask(__name__)

#@app.route('/')
#def index():
#    return render_template("index.html")

#if __name__ == '__main__':
#    app.run()
from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "SuperSecretKey"

DB_NAME = "database.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

#initiaizting db
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialized.")

#login
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_db_connection()
        user = conn.execute(#fix this later
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session["username"] = username
            return redirect(url_for("home"))

        return render_template("index.html",
                               message="Wrong username or password",
                               username=username)

    return render_template("index.html", message="")

#make a register route 
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm = request.form.get("confirm")

        if password != confirm:
            return render_template("register.html",
                                   message="Passwords do not match")

        try:
            conn = get_db_connection()#start from here today
            conn.execute(
                "INSERT INTO users(username, password) VALUES(?, ?)",
                (username, password)
            )
            conn.commit()
            conn.close()

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            return render_template("register.html",
                                   message="Username already exists")

    return render_template("register.html", message="")

# website page route
@app.route('/home')
def home():
    if "username" not in session:
        return redirect(url_for("login"))

    return render_template("home.html", user=session["username"])

#logout


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)  
#apple for repository