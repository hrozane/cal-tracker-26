from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "kcal_secret_2026"

DB = "kcal.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS lietotaji(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lietotajvards TEXT UNIQUE,
        vards TEXT,
        parole TEXT,
        dzimums TEXT,
        merkis TEXT,
        aktivitates TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS statistika(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lietotajs_id INTEGER,
        vecums INTEGER,
        svars REAL,
        augums REAL,
        aktivitates TEXT,
        dienas_kalorijas INTEGER
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS ieraksti(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lietotajs_id INTEGER,
        produkts TEXT,
        kalorijas INTEGER,
        datums TEXT
    )
    """)

    conn.commit()
    conn.close()

@app.route("/sakums") #sākuma lapa, kur ir nosaukums, īss apraksts un poga, kas novirza uz tālāku darbību
def sakums():
    return render_template("sakums.html")

@app.route("/registreties", methods=["GET", "POST"])#reģistrācijas lapa, kurā jāreģistrējas jaunajiem lietotājiem
def registreties():
    if request.method == "POST":
        lietotajs = request.form.get("lietotajs")
        vards = request.form.get("vards")
        parole = request.form.get("parole")
        dzimums = request.form.get("dzimums")
        merkis = request.form.get("merkis")
        aktivitates = request.form.get("aktivitate")
        parole_hash = generate_password_hash(parole)
        try:
            conn = get_db()
            c = conn.cursor()
            c.execute("""INSERT INTO lietotaji (lietotajvards, vards, parole, dzimums, merkis, aktivitates)
            VALUES (?, ?, ?, ?, ?, ?)""", (lietotajs, vards, parole_hash, dzimums, merkis, aktivitates))
            conn.commit()
            conn.close()
            flash("Profils veiksmīgi izveidots!", "success")
            return redirect(url_for("pievienoties"))
        except sqlite3.IntegrityError:
            flash("Šāds lietotājvārds jau eksistē!", "danger")
    return render_template("registreties.html")

@app.route("/pievienoties", methods=["GET", "POST"])#ja lietotājs ir jau reģistrējies, tad reģistrācijas vietā pats novirza sevi uz pieteikšanās lapu, kur ievada lietotājvārdu un paroli
def pievienoties():
    if request.method == "POST":
        lietotajs = request.form.get("lietotajs")
        parole = request.form.get("parole")
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM lietotaji WHERE lietotajvards = ?", (lietotajs,))
        atbilde = c.fetchone()
        conn.close()
        if atbilde and check_password_hash(atbilde["parole"], parole):
            session["id"] = atbilde["id"]
            session["lietotajs"] = atbilde["lietotajvards"]
            session["vards"] = atbilde["vards"]
            return redirect(url_for("profils"))
        else:
            flash("Nepareizs lietotājvārds vai parole!", "danger")
    return render_template("pievienoties.html")

@app.route("/iziet")#uzspiežot pogu iziet labajā augšējā stūrī, lietotājs iziet no sava profila un atkal ir sākuma lapā
def iziet():
    session.clear()
    return redirect(url_for("sakums"))

@app.route("/kalk", methods=["GET", "POST"])#šajā lapā lietotājs ievadot savus datus un mērķi aprēķina cik kalorijas dienā ir jāuzņem
def kalk():

    if "id" not in session:
        return redirect(url_for("pievienoties"))
    rezultats = None
    if request.method == "POST":
        vecums = int(request.form.get("vecums"))
        svars = float(request.form.get("svars"))
        augums = float(request.form.get("augums"))
        dzimums = request.form.get("dzimums")
        aktivitates = float(request.form.get("aktivitate"))
        merkis = request.form.get("merkis")
        if dzimums == "v":
            bmr = 10 * svars + 6.25 * augums - 5 * vecums + 5
        else:
            bmr = 10 * svars + 6.25 * augums - 5 * vecums - 161
        kcal = int(bmr * aktivitates)
        if merkis == "z":
            kcal -= 300
        elif merkis == "u":
            kcal += 300
        rezultats = kcal
        conn = get_db()
        c = conn.cursor()
        c.execute("""
        INSERT INTO statistika
        (lietotajs_id, vecums, svars, augums, aktivitates, dienas_kalorijas)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (session["id"], vecums, svars, augums, aktivitates, kcal))
        conn.commit()
        conn.close()
    return render_template("kalk.html", rezultats=rezultats)

@app.route("/est", methods=["GET", "POST"])#šajā lapā lietotājs reģistrē katru ēšanas reizi un kalorijas, kas pēc tam tiek saglabātas arī viņa profilā
def est():
    if "id" not in session:
        return redirect(url_for("pievienoties"))
    if request.method == "POST":
        produkts = request.form.get("produkts")
        kalorijas = int(request.form.get("kalorijas"))
        conn = get_db()
        c = conn.cursor()
        c.execute("""
        INSERT INTO ieraksti(lietotajs_id, produkts, kalorijas, datums)
        VALUES (?, ?, ?, ?)""", (session["id"],produkts,kalorijas,datetime.now().strftime("%Y-%m-%d")))
        conn.commit()
        conn.close()
        flash("Maltīte pievienota!", "success")
    conn = get_db()
    c = conn.cursor()
    c.execute("""SELECT * FROM ieraksti WHERE lietotajs_id = ? ORDER BY id DESC""", (session["id"],))
    ieraksti = c.fetchall()
    conn.close()
    return render_template("est.html", ieraksti=ieraksti)

@app.route("/profils")#lietotāja profils, kur ir redzama lietotāja informācija un uzņemtās kalorijas konkrētajā dienā
def profils():
    if "id" not in session:
        return redirect(url_for("pievienoties"))
    conn = get_db()
    c = conn.cursor()
    c.execute("""
    SELECT * FROM statistika WHERE lietotajs_id = ? ORDER BY id DESC LIMIT 1
    """, (session["id"],))
    stats = c.fetchone()
    c.execute("""
    SELECT SUM(kalorijas) as summa FROM ieraksti WHERE lietotajs_id = ?
    """, (session["id"],))
    kcal = c.fetchone()
    conn.close()
    return render_template("profils.html",stats=stats,kcal=kcal)
@app.route("/par")# primitīva lapa par mājaslapu, ko tā dara un kāds ir tās mērķis
def par():
    return render_template("par.html")
if __name__ == "__main__":
    init_db()
    app.run(debug=True)