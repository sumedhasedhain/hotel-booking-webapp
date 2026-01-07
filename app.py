from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector

app = Flask(__name__, template_folder='app/templates', static_folder='static', static_url_path="/")

app.secret_key = 'secret123'

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  
    'database': 'british_db',
    'port': 3306  
}

def get_db_connection():
    """Create and return a database connection"""
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print(f"Database connection error: {err}")
        return None

@app.after_request
def disable_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# Default route
@app.route('/')
def index():
    return render_template("index.html")

# Login page
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db_connection()
        if db:
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                session['loggedin'] = True
                session['id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                
                cursor.close()
                db.close()
                return redirect(url_for('dashboard'))
            else:
                msg = 'Invalid username or password!'
            
            cursor.close()
            db.close()
        else:
            msg = 'Database connection failed!'
    
    return render_template("login.html", msg=msg)

# Register page
@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        
        db = get_db_connection()
        if db:
            cursor = db.cursor()
            
            cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (username, email))
            account = cursor.fetchone()
            
            if account:
                msg = 'Account already exists!'
            elif not username or not password or not email:
                msg = 'Please fill out all fields!'
            else:
                hashed_password = generate_password_hash(password)
                
                cursor.execute(
                    "INSERT INTO users (username, password, email) VALUES (%s, %s, %s)",
                    (username, hashed_password, email)
                )
                db.commit()
                msg = 'Registration successful! You can now login.'
            
            cursor.close()
            db.close()
        else:
            msg = 'Database connection failed!'
    
    return render_template("register.html", msg=msg)

# Dashboard (after login)
@app.route('/dashboard')
def dashboard():
    if 'loggedin' in session:
        return render_template('dashboard.html', username=session['username'])
    return redirect(url_for('login'))

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Edit Profile
@app.route('/edit-profile', methods=['GET', 'POST'])
def edit_profile():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    msg = ''
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        
        db = get_db_connection()
        if db:
            cursor = db.cursor(dictionary=True)
            
            # Get current user data
            cursor.execute("SELECT * FROM users WHERE id = %s", (session['id'],))
            user = cursor.fetchone()
            
            if not user:
                msg = 'User not found!'
                cursor.close()
                db.close()
                return render_template('dashboard.html', msg=msg)
            
            # Check if username or email is being changed and already exists for another user
            if username != user['username'] or email != user['email']:
                cursor.execute(
                    "SELECT * FROM users WHERE (username = %s OR email = %s) AND id != %s",
                    (username, email, session['id'])
                )
                existing_user = cursor.fetchone()
                if existing_user:
                    msg = 'Username or email already exists!'
                    cursor.close()
                    db.close()
                    return render_template('dashboard.html', msg=msg, username=session['username'])
            
            # If new password is provided, verify current password
            if new_password:
                if not current_password:
                    msg = 'Please provide current password to change password!'
                    cursor.close()
                    db.close()
                    return render_template('dashboard.html', msg=msg, username=session['username'])
                
                if not check_password_hash(user['password'], current_password):
                    msg = 'Current password is incorrect!'
                    cursor.close()
                    db.close()
                    return render_template('dashboard.html', msg=msg, username=session['username'])
                
                # Update with new password
                hashed_password = generate_password_hash(new_password)
                cursor.execute(
                    "UPDATE users SET username = %s, email = %s, password = %s WHERE id = %s",
                    (username, email, hashed_password, session['id'])
                )
            else:
                # Update without changing password
                cursor.execute(
                    "UPDATE users SET username = %s, email = %s WHERE id = %s",
                    (username, email, session['id'])
                )
            
            db.commit()
            
            # Update session with new username
            session['username'] = username
            
            msg = 'Profile updated successfully!'
            flash('Profile updated successfully!', 'success')
            
            cursor.close()
            db.close()
        else:
            msg = 'Database connection failed!'
    
    return redirect(url_for('dashboard'))

# Delete Account
@app.route('/delete-account', methods=['POST'])
def delete_account():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    password = request.form.get('password')
    
    if not password:
        flash('Please provide your password to delete account!', 'error')
        return redirect(url_for('dashboard'))
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        # Verify password before deleting
        cursor.execute("SELECT * FROM users WHERE id = %s", (session['id'],))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password'], password):
            # Delete user account
            cursor.execute("DELETE FROM users WHERE id = %s", (session['id'],))
            db.commit()
            
            cursor.close()
            db.close()
            
            # Clear session and redirect to home
            session.clear()
            flash('Account deleted successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Incorrect password!', 'error')
            cursor.close()
            db.close()
            return redirect(url_for('dashboard'))
    else:
        flash('Database connection failed!', 'error')
        return redirect(url_for('dashboard'))

# Privacy Policy page
@app.route('/privacy-policy')
def privacy_policy():
    return render_template("privacy_policy.html")

# Hotels listing page
@app.route('/hotels')
def hotels():
    return render_template("hotels.html")

# Individual hotel detail pages
@app.route('/hotels/aberdeen')
def hotel_aberdeen():
    return render_template("hotels/aberdeen.html")

@app.route('/hotels/belfast')
def hotel_belfast():
    return render_template("hotels/belfast.html")

@app.route('/hotels/birmingham')
def hotel_birmingham():
    return render_template("hotels/birmingham.html")

@app.route('/hotels/bristol')
def hotel_bristol():
    return render_template("hotels/bristol.html")

@app.route('/hotels/cardiff')
def hotel_cardiff():
    return render_template("hotels/cardiff.html")

@app.route('/hotels/edinburgh')
def hotel_edinburgh():
    return render_template("hotels/edinburgh.html")

@app.route('/hotels/glasgow')
def hotel_glasgow():
    return render_template("hotels/glasgow.html")

@app.route('/hotels/london')
def hotel_london():
    return render_template("hotels/london.html")

@app.route('/hotels/manchester')
def hotel_manchester():
    return render_template("hotels/manchester.html")

@app.route('/hotels/newcastle')
def hotel_newcastle():
    return render_template("hotels/newcastle.html")

@app.route('/hotels/norwich')
def hotel_norwich():
    return render_template("hotels/norwich.html")

@app.route('/hotels/nottingham')
def hotel_nottingham():
    return render_template("hotels/nottingham.html")

@app.route('/hotels/oxford')
def hotel_oxford():
    return render_template("hotels/oxford.html")

@app.route('/hotels/plymouth')
def hotel_plymouth():
    return render_template("hotels/plymouth.html")

@app.route('/hotels/swansea')
def hotel_swansea():
    return render_template("hotels/swansea.html")

@app.route('/hotels/bournemouth')
def hotel_bournemouth():
    return render_template("hotels/bournemouth.html")

@app.route('/hotels/kent')
def hotel_kent():
    return render_template("hotels/kent.html")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
