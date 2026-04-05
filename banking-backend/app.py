from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_pymongo import PyMongo
import bcrypt

app = Flask(__name__)
app.secret_key = "your_secret_key_here"
app.config["MONGO_URI"] = "mongodb://mongo:27017/bank_app"
mongo = PyMongo(app)

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        users = mongo.db.users
        email = request.form["email"]
        existing = users.find_one({"email": email})
        if existing:
            flash("Email already registered.", "danger")
            return render_template("register.html")
        hashed = bcrypt.hashpw(request.form["password"].encode("utf-8"), bcrypt.gensalt())
        users.insert_one({"email": email, "password": hashed, "balance": 0.0})
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        users = mongo.db.users
        user = users.find_one({"email": request.form["email"]})
        if user and bcrypt.checkpw(request.form["password"].encode("utf-8"), user["password"]):
            session["email"] = request.form["email"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "email" not in session:
        return redirect(url_for("login"))
    user = mongo.db.users.find_one({"email": session["email"]})
    return render_template("dashboard.html", email=session["email"], balance=user["balance"])

@app.route("/deposit", methods=["POST"])
def deposit():
    if "email" not in session:
        return redirect(url_for("login"))
    try:
        amount = float(request.form["amount"])
        if amount > 0:
            mongo.db.users.update_one({"email": session["email"]}, {"$inc": {"balance": amount}})
    except ValueError:
        pass
    return redirect(url_for("dashboard"))

@app.route("/withdraw", methods=["POST"])
def withdraw():
    if "email" not in session:
        return redirect(url_for("login"))
    try:
        amount = float(request.form["amount"])
        user = mongo.db.users.find_one({"email": session["email"]})
        if amount > 0 and user["balance"] >= amount:
            mongo.db.users.update_one({"email": session["email"]}, {"$inc": {"balance": -amount}})
    except ValueError:
        pass
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.pop("email", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)