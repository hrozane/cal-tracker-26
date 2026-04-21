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
	return render_template("registreties.html")
@app.route("/pievienoties")
def pievienoties():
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
