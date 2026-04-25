from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# Dummy login
USERNAME = "admin"
PASSWORD = "1234"

def init_db():
    conn = sqlite3.connect("contacts.db")
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# 🔐 LOGIN
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USERNAME and request.form["password"] == PASSWORD:
            session["user"] = USERNAME
            return redirect("/home")
    return render_template("login.html")

# 🏠 HOME + SEARCH
@app.route("/home")
def index():
    if "user" not in session:
        return redirect("/")

    search = request.args.get("search", "")

    conn = sqlite3.connect("contacts.db")
    cur = conn.cursor()

    if search:
        cur.execute("SELECT * FROM contacts WHERE name LIKE ?", ('%' + search + '%',))
    else:
        cur.execute("SELECT * FROM contacts")

    data = cur.fetchall()
    conn.close()

    return render_template("index.html", contacts=data, search=search)

# ADD
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        conn = sqlite3.connect("contacts.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)",
                    (request.form["name"], request.form["phone"], request.form["email"]))
        conn.commit()
        conn.close()
        return redirect("/home")
    return render_template("add.html")

# DELETE
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("contacts.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM contacts WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/home")

# EDIT
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = sqlite3.connect("contacts.db")
    cur = conn.cursor()

    if request.method == "POST":
        cur.execute("UPDATE contacts SET name=?, phone=?, email=? WHERE id=?",
                    (request.form["name"], request.form["phone"], request.form["email"], id))
        conn.commit()
        conn.close()
        return redirect("/home")

    cur.execute("SELECT * FROM contacts WHERE id=?", (id,))
    contact = cur.fetchone()
    conn.close()
    return render_template("edit.html", contact=contact)

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)