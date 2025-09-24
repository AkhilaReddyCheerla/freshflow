# ================== 📦 IMPORTS ==================
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from datetime import timedelta
import os
import mysql.connector

# ================== ⚙️ FLASK APP CONFIG ==================
app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.permanent_session_lifetime = timedelta(minutes=30)

# ✅ Image upload folder setup
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ================== 🛢️ DATABASE CONNECTION ==================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="freshflow_new"
)

# ================== 🧾 ROUTES ==================

# Register Page
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (email, password, role) VALUES (%s, %s, %s)", (email, password, role))
        db.commit()
        return redirect(url_for('login'))
    return render_template('register.html')


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        if user:
            session['email'] = email
            session['role'] = user[3]  # role is at index 3
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials. Please try again."
    return render_template('login.html')


# Dashboard Page
@app.route('/dashboard')
def dashboard():
    if 'email' in session:
        role = session['role']
        return render_template('dashboard.html', role=role)
    else:
        return redirect(url_for('login'))


# Seller Product Upload
@app.route('/upload_product', methods=['GET', 'POST'])
def upload_product():
    if 'email' not in session or session.get('role') != 'seller':
        return redirect(url_for('login'))

    if request.method == 'POST':
        seller_email = session['email']
        product_name = request.form['product_name']
        price_500g = request.form['price_500g']
        price_1kg = request.form['price_1kg']
        price_2kg = request.form['price_2kg']
        quantity_available = request.form['quantity_available']

        image_file = request.files['image_file']
        if image_file and image_file.filename != '':
            filename = secure_filename(image_file.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(image_path)
            image_url = f'uploads/{filename}'
        else:
            image_url = None

        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO products (seller_email, product_name, price_500g, price_1kg, price_2kg, quantity_available, image_url)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (seller_email, product_name, price_500g, price_1kg, price_2kg, quantity_available, image_url))
        db.commit()

        return "Product uploaded successfully!"

    return render_template('upload_product.html')


# Buyer View Products Page
@app.route('/view_products')
def view_products():
    if 'email' not in session or session.get('role') != 'buyer':
        return redirect(url_for('login'))

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    return render_template('buyer_view_products.html', products=products)


# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ================== 🚀 RUN APP ==================
if __name__ == '__main__':
    app.run(debug=True)
