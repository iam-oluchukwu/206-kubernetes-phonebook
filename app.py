import os

from flask import Flask, render_template, request
import pymysql

app = Flask(__name__)
mode = os.environ.get("PHONEBOOK_MODE", "manage")


def connect():
    return pymysql.connect(
        host=os.environ["MYSQL_HOST"],
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"],
        charset="utf8mb4",
        autocommit=True,
        connect_timeout=3,
    )


@app.get("/health")
def health():
    return "ok"


@app.get("/ready")
def ready():
    try:
        with connect() as db, db.cursor() as cursor:
            cursor.execute("SELECT id FROM contacts LIMIT 1")
    except pymysql.Error:
        return "database unavailable", 503
    return "ok"


@app.route("/", methods=["GET", "POST"])
def index():
    rows = None
    if mode == "search" and request.method == "POST":
        query = request.form.get("name", "").strip()
        with connect() as db, db.cursor() as cursor:
            cursor.execute(
                "SELECT name, number FROM contacts WHERE LOCATE(%s, name) > 0 ORDER BY name",
                (query,),
            )
            rows = cursor.fetchall()
    return render_template("index.html", mode=mode, rows=rows)


@app.post("/<any(add,update,delete):action>")
def change(action):
    if mode != "manage":
        return "Not found", 404
    name = request.form.get("name", "").strip()
    number = request.form.get("number", "").strip()
    if not name or len(name) > 100 or name.isdecimal():
        return render_template("index.html", mode=mode, message="Enter a valid name."), 400
    if action != "delete" and (not number.isascii() or not number.isdigit() or len(number) > 30):
        return render_template("index.html", mode=mode, message="Enter 1 to 30 digits."), 400

    try:
        with connect() as db, db.cursor() as cursor:
            if action == "add":
                count = cursor.execute("INSERT INTO contacts (name, number) VALUES (%s, %s)", (name, number))
            elif action == "update":
                count = cursor.execute("UPDATE contacts SET number = %s WHERE name = %s", (number, name))
            else:
                count = cursor.execute("DELETE FROM contacts WHERE name = %s", (name,))
    except pymysql.err.IntegrityError:
        return render_template("index.html", mode=mode, message="Name already exists."), 409

    message = "Change saved." if count else "No matching contact changed."
    return render_template("index.html", mode=mode, message=message)
