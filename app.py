from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import qrcode
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# MySQL connection
db = mysql.connector.connect(
    host=os.getenv("MYSQLHOST"),
    user=os.getenv("MYSQLUSER"),
    password=os.getenv("MYSQLPASSWORD"),
    database=os.getenv("MYSQLDATABASE"),
    port=os.getenv("MYSQLPORT")
)

cursor = db.cursor(dictionary=True)

# Ensure qr_codes folder exists
os.makedirs("static/qr_codes", exist_ok=True)


@app.route('/')
def index():
    cursor.execute("SELECT * FROM dogs ORDER BY id DESC")
    dogs = cursor.fetchall()
    return render_template('index.html', dogs=dogs)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        breed = request.form['breed']
        age = request.form['age']
        owner = request.form['owner']

        cursor.execute("INSERT INTO dogs (name, breed, age, owner) VALUES (%s, %s, %s, %s)",
                       (name, breed, age, owner))
        db.commit()
        dog_id = cursor.lastrowid

        # Generate QR code
        qr_data = f"http://localhost:5000/dog/{dog_id}"
        qr_img = qrcode.make(qr_data)
        qr_path = f"static/qr_codes/dog_{dog_id}.png"
        qr_img.save(qr_path)

        cursor.execute("UPDATE dogs SET qr_code=%s WHERE id=%s", (qr_path, dog_id))
        db.commit()

        flash("Dog registered successfully with QR code!", "success")
        return redirect(url_for('index'))

    return render_template('register.html')


@app.route('/dog/<int:dog_id>')
def dog_profile(dog_id):
    cursor.execute("SELECT * FROM dogs WHERE id=%s", (dog_id,))
    dog = cursor.fetchone()
    return render_template('dog_profile.html', dog=dog)


@app.route('/scan')
def scan():
    return render_template('scan.html')


if __name__ == '__main__':
    app.run(debug=True)
