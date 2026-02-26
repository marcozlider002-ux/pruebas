from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "super_secret_key_yensx"

DATABASE = "database.db"

# -------------------------
# CREAR BASE DE DATOS SI NO EXISTE
# -------------------------
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS licencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            clave TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# -------------------------
# HOME
# -------------------------
@app.route("/")
def home():
    return redirect("/generador")

# -------------------------
# GENERADOR (CONSUME STOCK)
# -------------------------
@app.route("/generador", methods=["GET", "POST"])
def generador():
    licencia = None
    mensaje = None

    if request.method == "POST":
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM licencias LIMIT 1")
        fila = cursor.fetchone()

        if fila:
            licencia = fila[1]
            cursor.execute("DELETE FROM licencias WHERE id = ?", (fila[0],))
            conn.commit()
        else:
            mensaje = "SIN STOCK DISPONIBLE"

        conn.close()

    return render_template("index.html", licencia=licencia, mensaje=mensaje)

# -------------------------
# LOGIN ADMIN
# -------------------------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if "admin" not in session:
        if request.method == "POST":
            password = request.form.get("password")
            if password == "1234":
                session["admin"] = True
                return redirect("/admin")
        return render_template("login.html")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM licencias")
    licencias = cursor.fetchall()
    conn.close()

    return render_template("admin.html", licencias=licencias)

# -------------------------
# AGREGAR LICENCIA
# -------------------------
@app.route("/add", methods=["POST"])
def add():
    if "admin" not in session:
        return redirect("/admin")

    clave = request.form.get("clave")

    if clave:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO licencias (clave) VALUES (?)", (clave,))
        conn.commit()
        conn.close()

    return redirect("/admin")

# -------------------------
# LOGOUT
# -------------------------
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/admin")

# -------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)