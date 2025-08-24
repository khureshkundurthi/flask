from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# 🔌 MongoDB connection
client = MongoClient("mongodb+srv://abcd:abcd@cluster0.rnpo0im.mongodb.net/?retryWrites=true&w=majority") # Replace with your MongoDB URI
db = client['userdb']
users_collection = db['users']

# 🏠 Home route
@app.route('/')
def home():
    return redirect(url_for('register'))

# 📝 Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        mobile = request.form['mobile']
        password = request.form['password']

        # Check if email already exists
        if users_collection.find_one({'email': email}):
            flash("Email already registered.")
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

        # Save to MongoDB
        users_collection.insert_one({
            'username': username,
            'email': email,
            'mobile': mobile,
            'password': hashed_password
        })

        flash("Registration successful! Please login.")
        return redirect(url_for('login'))

    return render_template('register.html')

# 🔐 Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = users_collection.find_one({'email': email})
        if user and check_password_hash(user['password'], password):
            return f"Welcome, {user['username']}!"
        else:
            flash("Invalid email or password.")
            return redirect(url_for('login'))

    return render_template('login.html')

# ❓ Forgot password route
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        user = users_collection.find_one({'email': email})

        if user:
            return redirect(url_for('reset_password', email=email))
        else:
            flash("Email not found.")
            return redirect(url_for('forgot_password'))

    return render_template('forgot_password.html')

# 🔁 Reset password route
@app.route('/reset-password/<email>', methods=['GET', 'POST'])
def reset_password(email):
    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        if new_password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for('reset_password', email=email))

        hashed = generate_password_hash(new_password, method='pbkdf2:sha256')

        users_collection.update_one(
            {'email': email},
            {'$set': {'password': hashed}}
        )

        flash("Password reset successful. Please login.")
        return redirect(url_for('login'))

    return render_template('reset_password.html', email=email)

# 🚀 Run the Flask app safely on Windows
if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
