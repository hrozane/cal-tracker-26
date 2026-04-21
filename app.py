from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
app = Flask(__name__)

app.secret_key = "parole123"

@app.route("/")
def sakums():
	return render_template("sakums.html")
@app.route("/registreties")
def registreties():
	if request.method == 'POST':
		lietotajs = request.form.get('lietotajs')
		parole = request.form.get('parole')
		dzimums = request.form.get('dzimums')
		merkis = request.form.get('merkis')
		

		conn = sqlite3.connect("kcal.db")
		conn.row_factory = sqlite3.Row
		c = conn.cursor()
		
		cur.execute("""
		INSERT INTO lietotaji (lietotajvards, vards, parole)
		VALUES (?, ?, ?)
		""", (lietotajs, vards, parole_hash))

		conn.commit()
		conn.close()

	return redirect(url_for('pieteikties'))
	return render_template("registreties.html")
@app.route("/pievienoties")
def pievienoties():
	if request.method == 'POST':
		lietotajs = request.form.get('lietotajs')
		parole = request.form.get('parole')

		conn = sqlite3.connect("kcal.db")
		conn.row_factory = sqlite3.Row
		c = conn.cursor()
		c.execute("SELECT * FROM lietotaji WHERE lietotajvards = ?", (lietotajs,))
		atbilde = c.fetchone()
		conn.close()
		if atbilde and check_password_hash(atbilde['parole'], parole):
			session["id"] = atbilde['id']
			session["lietotajs"] = atbilde['lietotajvards']
			session["vards"] = atbilde['vards']
			return redirect ('/')
		else:
			return "Nepareizi"
	return render_template("pievienoties.html")
@app.route("/base")
def base():
	pass 
@app.route("/kalk")
def kalk():
	pass 
@app.route("/rez")
def rez():
	pass 
@app.route("/profils")
def profils():
	return render_template("profils.html") 
@app.route("/est")
def est():
	pass 
@app.route("/rez2")
def rez2():
	pass 
@app.route("/par")
def par():
	return render_template("par.html")
if __name__ == "__main__":
	app.run(debug = True)
