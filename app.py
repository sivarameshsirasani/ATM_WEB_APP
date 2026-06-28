from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "atm_secret_key"


# ---------------- DATABASE CONNECTION ----------------
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sivaramesh@55555",      
        database="bank_db"
    )


# ---------------- LOGIN PAGE ----------------
@app.route("/")
def home():
    return render_template("login.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    pin = request.form["pin"]

    db = get_db()
    cursor = db.cursor(buffered=True)

    cursor.execute(
        "SELECT * FROM users WHERE username=%s AND pin=%s",
        (username, pin)
    )

    user = cursor.fetchone()

    cursor.close()
    db.close()

    if user:
        session["user"] = username
        return redirect("/dashboard")
    else:
        return "❌ Invalid Username or PIN"


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    db = get_db()
    cursor = db.cursor(buffered=True)

    # Balance
    cursor.execute(
        "SELECT balance FROM users WHERE username=%s",
        (session["user"],)
    )

    balance = cursor.fetchone()[0]

    # Transaction History
    cursor.execute(
        """
        SELECT type, amount
        FROM transactions
        WHERE username=%s
        ORDER BY id DESC
        """,
        (session["user"],)
    )

    transactions = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "dashboard.html",
        balance=balance,
        transactions=transactions
    )


# ---------------- DEPOSIT ----------------
@app.route("/deposit", methods=["POST"])
def deposit():

    if "user" not in session:
        return redirect("/")

    amount = int(request.form["amount"])

    if amount <= 0:
        return "❌ Please enter a valid deposit amount."

    db = get_db()
    cursor = db.cursor(buffered=True)

    cursor.execute(
        "SELECT balance FROM users WHERE username=%s",
        (session["user"],)
    )

    balance = cursor.fetchone()[0]

    new_balance = balance + amount

    cursor.execute(
        "UPDATE users SET balance=%s WHERE username=%s",
        (new_balance, session["user"])
    )

    cursor.execute(
        """
        INSERT INTO transactions(username,type,amount)
        VALUES(%s,%s,%s)
        """,
        (session["user"], "Deposit", amount)
    )

    db.commit()

    cursor.close()
    db.close()

    return redirect("/dashboard")


# ---------------- WITHDRAW ----------------
@app.route("/withdraw", methods=["POST"])
def withdraw():

    if "user" not in session:
        return redirect("/")

    amount = int(request.form["amount"])

    if amount <= 0:
        return "❌ Please enter a valid withdraw amount."

    db = get_db()
    cursor = db.cursor(buffered=True)

    cursor.execute(
        "SELECT balance FROM users WHERE username=%s",
        (session["user"],)
    )

    balance = cursor.fetchone()[0]

    if amount > balance:
        cursor.close()
        db.close()
        return "❌ Insufficient Balance"

    new_balance = balance - amount

    cursor.execute(
        "UPDATE users SET balance=%s WHERE username=%s",
        (new_balance, session["user"])
    )

    cursor.execute(
        """
        INSERT INTO transactions(username,type,amount)
        VALUES(%s,%s,%s)
        """,
        (session["user"], "Withdraw", amount)
    )

    db.commit()

    cursor.close()
    db.close()

    return redirect("/dashboard")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/")


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)