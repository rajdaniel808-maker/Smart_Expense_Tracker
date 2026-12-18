from flask import Flask,render_template,request,redirect,url_for,session
from database.db import get_db_connection
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)

app.secret_key = "expense_tracker_secret_key"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register",methods=["POST","GET"])
def register():
    messager = ""
    if request.method == "POST":
        full_name = request.form["full_name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            query = """
            INSERT INTO users(full_name,email,password_hash)
            VALUES(%s,%s,%s)"""

            cursor.execute(query,(full_name,email,hashed_password))
            connection.commit()

            messager = "Registration Successfull"
        except mysql.connector.IntegrityError:
            messager = "Email Already Registered"
        finally:
            cursor.close()
            connection.close()

    return render_template("register.html",message=messager)
@app.route("/login",methods=["POST","GET"])
def login():
    messagel = ""
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        connection = get_db_connection()
        cursor = connection.cursor()


        try:
            query = "SELECT *FROM users WHERE email = %s"
            cursor.execute(query,(email,))

            user = cursor.fetchone()

            if user and check_password_hash(user[3], password):
                session["user_id"] = user[0]
                session["full_name"] = user[1]

                return redirect(url_for("dashboard"))
            else:
                messagel = "Invalid email or password!"
        finally:
            cursor.close()
            connection.close()
    return render_template("login.html",message=messagel)

@app.route("/dashboard")
def dashboard():
     if "user_id" not in session:
        return redirect(url_for("login"))

     #return f"Welcome, {session['full_name']}!"
     return render_template("dashboard.html")
@app.route("/income",methods=["GET","POST"])
def income():
    messagei = ""
    if request.method == "POST":
        amount = request.form["amount"]
        source = request.form["source"]
        description = request.form["description"]
        income_date = request.form["income_date"]

        user_id = session["user_id"]

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            query = """INSERT INTO income(user_id,amount,source,description,income_date)
                      VALUES(%s,%s,%s,%s,%s)"""

            cursor.execute(query,(user_id,amount,source,description,income_date))

            connection.commit()

            messagei = "Income Added Successfully"
        finally:
            cursor.close()
            connection.close()
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT *FROM income WHERE user_id = %s ORDER BY income_date DESC",(session["user_id"],))
    incomes = cursor.fetchall()

    cursor.close()
    connection.close()
    return render_template("income.html",message=messagei,incomes=incomes)
@app.route("/logout")
def logout():
    session.clear()

    return redirect(url_for("login"))
if __name__ == "__main__":
    app.run(debug=True,port=5001)
    





