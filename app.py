from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
import mysql.connector
from datetime import datetime, timedelta
import random
import string
import os
from functools import wraps
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from io import BytesIO

app = Flask(__name__, template_folder='app/templates', static_folder='static', static_url_path="/")

app.secret_key = 'secret123'

# File upload configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'users')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# List of available hotel images
HOTEL_IMAGES = [
    'aberdeenHotel.jpg', 'belfastHotel.jpg', 'birminghamHotel.jpg', 
    'bournemouthHotel.jpg', 'bristolHotel.jpg', 'cardiffHotel.jpg', 
    'edinburghHotel.jpg', 'glasgowHotel.jpg', 'kentHotel.jpg', 
    'londonHotel.jpg', 'manchesterHotel.jpg', 'new CastleHotel.jpg', 
    'norwichHotel.jpg', 'nottinghamHotel.jpg', 'oxfordHotel.jpg', 
    'plymouthHotel.jpg', 'swanseaHotel.jpg'
]

def get_hotel_image(hotel_id, city):
    """Get hotel image filename, cycling through available images if city-specific image doesn't exist"""
    # Try city-specific image first
    city_image = f"{city.lower()}Hotel.jpg"
    image_path = os.path.join('static/images/homepage', city_image)
    
    if os.path.exists(image_path):
        return city_image
    
    # If city image doesn't exist, cycle through available images based on hotel ID
    image_index = (hotel_id - 1) % len(HOTEL_IMAGES)
    return HOTEL_IMAGES[image_index]

# Make function available in templates
app.jinja_env.globals.update(get_hotel_image=get_hotel_image)

# Base URL for activation links
# BASE_URL = 'http://127.0.0.1:5001' 
BASE_URL = 'https://24071223.tbcstudentserver.com'

# Flask-Mail configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'sedhainsumedha@gmail.com'
app.config['MAIL_PASSWORD'] = 'pyjnpocoofzdcqui'
app.config['MAIL_DEFAULT_SENDER'] = 'sedhainsumedha@gmail.com'

mail = Mail(app)
serializer = URLSafeTimedSerializer(app.secret_key)

db_config = {
    'host': '103.191.208.50',
    'user': 'sacstrsx_24071223',
    'password': 'e5ZY)A]4[Dq1!nQ6',  
    'database': 'sacstrsx_24071223',
    'port': 3306  
}

# db_config = {
#     'host': 'localhost',
#     'user': 'root',
#     'password': 'sedhainsumedha',  
#     'database': 'british_db',
#     'port': 3306  
# }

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

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'loggedin' not in session or session.get('role') != 'admin':
            flash('Admin access required or you do not have permission', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def send_activation_email(email, username):
    """Send activation email to new user"""
    try:
        # Generate activation token
        token = serializer.dumps(email, salt='email-confirm')
        activation_link = f"{BASE_URL}/activate/{token}"
        
        # Create email message
        msg = Message('Activate Your World Hotels Account',
                      sender=app.config['MAIL_USERNAME'],
                      recipients=[email])
        
        msg.html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
              <h2 style="color: #2c5f7c;">Welcome to World Hotels, {username}!</h2>
              <p>Click the link below to activate your account:</p>
              <p style="word-break: break-all; color: #2c5f7c;">{activation_link}</p>
              <p style="color: #999; font-size: 12px; margin-top: 30px;">
                If you didn't create this account, please ignore this email.
              </p>
          </body>
        </html>
        """
        
        # Send email
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_booking_confirmation_email(booking_details):
    """Send booking confirmation email to user"""
    try:
        email = booking_details['email']
        username = booking_details['username']
        
        msg = Message('Booking Confirmation - World Hotels',
                      sender=app.config['MAIL_USERNAME'],
                      recipients=[email])
        
        msg.html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
              <h2 style="color: #2c5f7c;">Booking Confirmation</h2>
              <p>Dear {username},</p>
              <p>Your booking has been confirmed successfully!</p>
              
                <h3 style="color: #2c5f7c; margin-top: 0;">Booking Details</h3>
                <p><strong>Booking Reference:</strong> {booking_details['booking_reference']}</p>
                <p><strong>Hotel:</strong> {booking_details['hotel_name']}</p>
                <p><strong>Location:</strong> {booking_details['city']}, {booking_details['region']}</p>
                <p><strong>Room Type:</strong> {booking_details['room_type']}</p>
                <p><strong>Check-in:</strong> {booking_details['check_in']}</p>
                <p><strong>Check-out:</strong> {booking_details['check_out']}</p>
                <p><strong>Number of Nights:</strong> {booking_details['number_of_nights']}</p>
                <p><strong>Total Price:</strong> {booking_details['currency_symbol']}{booking_details['total_price']:.2f} {booking_details['currency_code']}</p>
            
                <p>Thank you for choosing World Hotels. We look forward to hosting you!</p>
              
            <p style="color: #999; font-size: 12px; margin-top: 30px;">
            If you have any questions about your booking, please contact us.
            </p>
          </body>
        </html>
        """
        
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Error sending booking confirmation email: {e}")
        return False

# Homepage with featured hotels
@app.route('/')
def index():
    db = get_db_connection()
    hotels = []
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM hotels LIMIT 6")
        hotels = cursor.fetchall()
        cursor.close()
        db.close()
    return render_template("index.html", hotels=hotels)

# About page
@app.route('/about')
def about():
    return render_template("about.html")

# Contact page
@app.route('/contact')
def contact():
    return render_template("contact.html")

# User login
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
                # Check if account is activated (admin accounts bypass this)
                if not user.get('is_active', False) and user['role'] != 'admin':
                    msg = 'Please activate your account first. Check your email for the activation link.'
                    cursor.close()
                    db.close()
                    return render_template("login.html", msg=msg)
                
                session['loggedin'] = True
                session['id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                
                cursor.close()
                db.close()
                
                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('dashboard'))
            else:
                msg = 'Invalid username or password!'
            
            cursor.close()
            db.close()
        else:
            msg = 'Database connection failed!'
    
    return render_template("login.html", msg=msg)

# User registration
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
                hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
                
                cursor.execute(
                    "INSERT INTO users (username, password, email, is_active) VALUES (%s, %s, %s, FALSE)",
                    (username, hashed_password, email)
                )
                db.commit()
                
                # Send activation email
                if send_activation_email(email, username):
                    msg = 'Registration successful! Please check your email to activate your account.'
                else:
                    msg = 'Registration successful, but failed to send activation email. Please contact support.'
            
            cursor.close()
            db.close()
        else:
            msg = 'Database connection failed!'
    
    return render_template("register.html", msg=msg)

# Account activation route
@app.route('/activate/<token>')
def activate_account(token):
    try:
        # Validate token (expires after 1 hour)
        email = serializer.loads(token, salt='email-confirm', max_age=3600)
        
        db = get_db_connection()
        if db:
            cursor = db.cursor(dictionary=True)
            
            # Find user with this email
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            
            if user:
                if user['is_active']:
                    flash('Your account is already activated. Please login.', 'info')
                else:
                    # Activate the account
                    cursor.execute(
                        "UPDATE users SET is_active = TRUE WHERE id = %s",
                        (user['id'],)
                    )
                    db.commit()
                    flash('Account activated successfully! You can now login.', 'success')
                
                cursor.close()
                db.close()
                return redirect(url_for('login'))
            else:
                cursor.close()
                db.close()
                flash('User not found!', 'error')
                return redirect(url_for('register'))
        else:
            flash('Database connection failed!', 'error')
            return redirect(url_for('register'))
    except Exception as e:
        flash('Activation link is invalid or has expired!', 'error')
        return redirect(url_for('register'))

# User dashboard with bookings
@app.route('/dashboard')
def dashboard():
    if 'loggedin' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
            
        db = get_db_connection()
        if db:
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT username, email, role, created_at, profile_picture FROM users WHERE id = %s", (session['id'],))
            user = cursor.fetchone()
            
            cursor.execute("""
                SELECT b.*, h.name as hotel_name, h.city
                FROM bookings b
                JOIN hotels h ON b.hotel_id = h.id
                WHERE b.user_id = %s
                ORDER BY b.booking_date DESC
            """, (session['id'],))
            bookings = cursor.fetchall()
            
            cursor.close()
            db.close()
            return render_template('dashboard.html', username=session['username'], user=user, bookings=bookings)
        return render_template('dashboard.html', username=session['username'], bookings=[])
    return redirect(url_for('login'))

# User logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Edit user profile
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
            
            cursor.execute("SELECT * FROM users WHERE id = %s", (session['id'],))
            user = cursor.fetchone()
            
            if not user:
                msg = 'User not found!'
                cursor.close()
                db.close()
                return render_template('dashboard.html', msg=msg)
            
            # Handle profile picture upload
            profile_picture = user.get('profile_picture')  # Keep existing picture by default
            if 'profile_picture' in request.files:
                file = request.files['profile_picture']
                if file and file.filename != '':
                    if allowed_file(file.filename):
                        # Delete old profile picture if it exists
                        if user.get('profile_picture'):
                            old_pic_path = os.path.join(app.config['UPLOAD_FOLDER'], user['profile_picture'])
                            if os.path.exists(old_pic_path):
                                try:
                                    os.remove(old_pic_path)
                                except Exception as e:
                                    print(f"Error deleting old profile picture: {e}")
                        
                        # Save new profile picture with unique filename
                        filename = secure_filename(file.filename)
                        # Add timestamp to make filename unique
                        name, ext = os.path.splitext(filename)
                        unique_filename = f"{session['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                        file.save(file_path)
                        profile_picture = unique_filename
                    else:
                        flash('Invalid file type. Only PNG, JPG, JPEG, and GIF are allowed.', 'danger')
                        cursor.close()
                        db.close()
                        return redirect(url_for('dashboard'))
            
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
                
                hashed_password = generate_password_hash(new_password, method='pbkdf2:sha256')
                cursor.execute(
                    "UPDATE users SET username = %s, email = %s, password = %s, profile_picture = %s WHERE id = %s",
                    (username, email, hashed_password, profile_picture, session['id'])
                )
            else:
                cursor.execute(
                    "UPDATE users SET username = %s, email = %s, profile_picture = %s WHERE id = %s",
                    (username, email, profile_picture, session['id'])
                )
            
            db.commit()
            
            session['username'] = username
            
            msg = 'Profile updated successfully!'
            flash('Profile updated successfully!', 'success')
            
            cursor.close()
            db.close()
        else:
            msg = 'Database connection failed!'
    
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('dashboard'))

# Delete user account
@app.route('/delete-account', methods=['POST'])
def delete_account():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        
        cursor.execute("DELETE FROM users WHERE id = %s", (session['id'],))
        db.commit()
        
        cursor.close()
        db.close()
        
        session.clear()
        flash('Account deleted successfully!', 'success')
        return redirect(url_for('index'))
    else:
        flash('Database connection failed!', 'error')
        return redirect(url_for('dashboard'))

# Privacy policy page
@app.route('/privacy-policy')
def privacy_policy():
    return render_template("privacy_policy.html")

# Hotels listing with search filters
@app.route('/hotels')
def hotels():
    # Get or set currency in session
    currency = request.args.get('currency', session.get('currency', 'GBP'))
    session['currency'] = currency
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        city = request.args.get('city', '')
        check_in = request.args.get('check_in', '')
        check_out = request.args.get('check_out', '')
        room_type = request.args.get('room_type', '')
        guests = request.args.get('guests', 1, type=int)
        
        query = "SELECT * FROM hotels WHERE 1=1"
        params = []
        
        if city:
            query += " AND city LIKE %s"
            params.append(f"%{city}%")
        
        cursor.execute(query, params)
        hotels_list = cursor.fetchall()
        
        # Convert prices if not GBP
        if currency != 'GBP':
            for hotel in hotels_list:
                hotel['peak_season_price'] = convert_price(hotel['peak_season_price'], 'GBP', currency)
                hotel['off_season_price'] = convert_price(hotel['off_season_price'], 'GBP', currency)
        
        cursor.execute("SELECT DISTINCT city FROM hotels ORDER BY city")
        cities = [row['city'] for row in cursor.fetchall()]
        
        # Get all active currencies
        cursor.execute("SELECT * FROM currencies WHERE is_active = TRUE ORDER BY currency_code")
        currencies = cursor.fetchall()
        
        # Get currency info
        cursor.execute("SELECT * FROM currencies WHERE currency_code = %s", (currency,))
        currency_info = cursor.fetchone()
        
        cursor.close()
        db.close()
        
        return render_template("hotels.html", 
                             hotels=hotels_list, 
                             cities=cities,
                             currencies=currencies,
                             currency=currency,
                             currency_info=currency_info,
                             search_params={
                                 'city': city,
                                 'check_in': check_in,
                                 'check_out': check_out,
                                 'room_type': room_type,
                                 'guests': guests
                             })
    return render_template("hotels.html", hotels=[], cities=[], currencies=[], currency=currency)

# Hotel details page
@app.route('/hotel/<int:hotel_id>')
def hotel_details(hotel_id):
    # Get currency from query params or session
    currency = request.args.get('currency', session.get('currency', 'GBP'))
    session['currency'] = currency
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM hotels WHERE id = %s", (hotel_id,))
        hotel = cursor.fetchone()
        
        if not hotel:
            cursor.close()
            db.close()
            flash('Hotel not found!', 'error')
            return redirect(url_for('hotels'))
        
        # Convert prices if not GBP
        if currency != 'GBP':
            hotel['peak_season_price'] = convert_price(hotel['peak_season_price'], 'GBP', currency)
            hotel['off_season_price'] = convert_price(hotel['off_season_price'], 'GBP', currency)
        
        cursor.execute("SELECT * FROM room_types")
        room_types = cursor.fetchall()
        
        # Get all active currencies
        cursor.execute("SELECT * FROM currencies WHERE is_active = TRUE ORDER BY currency_code")
        currencies = cursor.fetchall()
        
        # Get currency info
        cursor.execute("SELECT * FROM currencies WHERE currency_code = %s", (currency,))
        currency_info = cursor.fetchone()
        
        cursor.close()
        db.close()
        
        today = datetime.now().date()
        min_date = (today + timedelta(days=1)).isoformat()
        max_date = (today + timedelta(days=90)).isoformat()
        min_checkout_date = (today + timedelta(days=2)).isoformat()
        
        return render_template("hotel_details.html", hotel=hotel, room_types=room_types, 
                             currencies=currencies, currency=currency, currency_info=currency_info,
                             min_date=min_date, max_date=max_date, min_checkout_date=min_checkout_date)
    
    flash('Database connection failed!', 'error')
    return redirect(url_for('hotels'))

def is_peak_season(check_in_date):
    month = check_in_date.month
    return month in [4, 5, 6, 7, 8, 11, 12]

def calculate_advance_discount(check_in_date):
    today = datetime.now().date()
    days_advance = (check_in_date - today).days
    
    if days_advance >= 80 and days_advance <= 90:
        return 30
    elif days_advance >= 60 and days_advance <= 79:
        return 20
    elif days_advance >= 45 and days_advance <= 59:
        return 10
    else:
        return 0

def generate_booking_reference():
    return 'WH' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def get_exchange_rate(from_currency='GBP', to_currency='GBP'):
    """Get exchange rate from database"""
    if from_currency == to_currency:
        return 1.0
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT rate FROM exchange_rates 
            WHERE from_currency = %s AND to_currency = %s
            ORDER BY effective_from DESC LIMIT 1
        """, (from_currency, to_currency))
        result = cursor.fetchone()
        cursor.close()
        db.close()
        
        if result:
            return float(result['rate'])
    return 1.0

def convert_price(price, from_currency='GBP', to_currency='GBP'):
    """Convert price from one currency to another"""
    if from_currency == to_currency:
        return float(price) if price else 0.0
    
    rate = get_exchange_rate(from_currency, to_currency)
    return round(float(price) * rate, 2)

# Get active currencies
@app.route('/api/currencies')
def get_currencies():
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM currencies WHERE is_active = TRUE ORDER BY currency_code")
        currencies = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify(currencies)
    return jsonify([])

# Get exchange rate for conversion
@app.route('/api/exchange-rate')
def get_exchange_rate_api():
    from_curr = request.args.get('from', 'GBP')
    to_curr = request.args.get('to', 'GBP')
    rate = get_exchange_rate(from_curr, to_curr)
    return jsonify({'from': from_curr, 'to': to_curr, 'rate': rate})


# Create hotel booking
@app.route('/book/<int:hotel_id>', methods=['GET', 'POST'])
def book_hotel(hotel_id):
    if 'loggedin' not in session:
        flash('Please login to make a booking!', 'error')
        return redirect(url_for('login'))
    
    # Check if user account is activated
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT is_active, role FROM users WHERE id = %s", (session['id'],))
        user = cursor.fetchone()
        cursor.close()
        db.close()
        
        if user and not user.get('is_active', False) and user.get('role') != 'admin':
            flash('Please activate your account first to make bookings. Check your email for the activation link.', 'error')
            return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        try:
            check_in = datetime.strptime(request.form['check_in'], '%Y-%m-%d').date()
            check_out = datetime.strptime(request.form['check_out'], '%Y-%m-%d').date()
            room_type_id = int(request.form['room_type_id'])
            number_of_guests = int(request.form['number_of_guests'])
            
            # Validations
            today = datetime.now().date()
            if check_in < today:
                flash('Check-in date cannot be in the past!', 'error')
                return redirect(url_for('hotel_details', hotel_id=hotel_id))
            
            if check_out <= check_in:
                flash('Check-out date must be after check-in date!', 'error')
                return redirect(url_for('hotel_details', hotel_id=hotel_id))
            
            number_of_nights = (check_out - check_in).days
            if number_of_nights > 30:
                flash('Maximum stay is 30 days. Please make separate bookings!', 'error')
                return redirect(url_for('hotel_details', hotel_id=hotel_id))
            
            days_advance = (check_in - today).days
            if days_advance > 90:
                flash('Bookings can only be made up to 3 months in advance!', 'error')
                return redirect(url_for('hotel_details', hotel_id=hotel_id))
            
            db = get_db_connection()
            if db:
                cursor = db.cursor(dictionary=True)
                
                cursor.execute("SELECT * FROM hotels WHERE id = %s", (hotel_id,))
                hotel = cursor.fetchone()
                
                cursor.execute("SELECT * FROM room_types WHERE id = %s", (room_type_id,))
                room_type = cursor.fetchone()
                
                if number_of_guests > room_type['max_guests']:
                    flash(f"{room_type['type_name']} room can accommodate maximum {room_type['max_guests']} guests!", 'error')
                    cursor.close()
                    db.close()
                    return redirect(url_for('hotel_details', hotel_id=hotel_id))
                
                cursor.execute("""
                    SELECT COUNT(*) as booked_count
                    FROM bookings
                    WHERE hotel_id = %s 
                    AND booking_status = 'confirmed'
                    AND NOT (check_out_date <= %s OR check_in_date >= %s)
                """, (hotel_id, check_in, check_out))
                
                result = cursor.fetchone()
                booked_count = result['booked_count'] if result else 0
                
                if booked_count >= hotel['total_rooms']:
                    flash('Hotel is fully booked for selected dates!', 'error')
                    cursor.close()
                    db.close()
                    return redirect(url_for('hotel_details', hotel_id=hotel_id))
                
                base_price = float(hotel['peak_season_price'] if is_peak_season(check_in) else hotel['off_season_price'])
                room_price_per_night = base_price * float(room_type['price_multiplier'])
                extra_guest_charge = 0
                if room_type['type_name'] == 'Double' and number_of_guests == 2:
                    extra_guest_charge = base_price * 0.10 * number_of_nights
                
                total_room_price = (room_price_per_night * number_of_nights) + extra_guest_charge
                discount_percent = calculate_advance_discount(check_in)
                discount_amount = total_room_price * (discount_percent / 100)
                final_price_gbp = total_room_price - discount_amount
                
                # Get user's selected currency and convert
                currency = session.get('currency', 'GBP')
                exchange_rate = get_exchange_rate('GBP', currency)
                final_price = convert_price(final_price_gbp, 'GBP', currency)
                
                booking_reference = generate_booking_reference()
                cursor.execute("""
                    INSERT INTO bookings 
                    (booking_reference, user_id, hotel_id, check_in_date, check_out_date, 
                     number_of_nights, total_price, currency_code, exchange_rate, total_price_gbp, booking_status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'confirmed')
                """, (booking_reference, session['id'], hotel_id, check_in, check_out,
                       number_of_nights, final_price, currency, exchange_rate, final_price_gbp))
                
                booking_id = cursor.lastrowid
                cursor.execute("""
                    INSERT INTO booking_rooms 
                    (booking_id, room_type_id, room_price)
                    VALUES (%s, %s, %s)
                """, (booking_id, room_type_id, room_price_per_night))
                
                db.commit()
                
                # Fetch booking details for email
                cursor.execute("""
                    SELECT b.*, h.name as hotel_name, h.city, h.region,
                           u.username, u.email, c.symbol as currency_symbol, c.currency_name,
                           rt.type_name as room_type
                    FROM bookings b
                    JOIN hotels h ON b.hotel_id = h.id
                    JOIN users u ON b.user_id = u.id
                    LEFT JOIN currencies c ON b.currency_code = c.currency_code
                    JOIN booking_rooms br ON br.booking_id = b.id
                    JOIN room_types rt ON br.room_type_id = rt.id
                    WHERE b.id = %s
                """, (booking_id,))
                
                booking_info = cursor.fetchone()
                
                cursor.close()
                db.close()
                
                # Send booking confirmation email
                if booking_info:
                    email_data = {
                        'email': booking_info['email'],
                        'username': booking_info['username'],
                        'booking_reference': booking_info['booking_reference'],
                        'hotel_name': booking_info['hotel_name'],
                        'city': booking_info['city'],
                        'region': booking_info['region'],
                        'room_type': booking_info['room_type'],
                        'check_in': booking_info['check_in_date'].strftime('%B %d, %Y'),
                        'check_out': booking_info['check_out_date'].strftime('%B %d, %Y'),
                        'number_of_nights': booking_info['number_of_nights'],
                        'total_price': booking_info['total_price'],
                        'currency_code': booking_info['currency_code'],
                        'currency_symbol': booking_info['currency_symbol'] or ''
                    }
                    send_booking_confirmation_email(email_data)
                
                flash('Booking created successfully!', 'success')
                return redirect(url_for('booking_receipt', booking_id=booking_id))
                
        except Exception as e:
            print(f"Booking error: {str(e)}")
            import traceback
            traceback.print_exc()
            flash(f'Error creating booking: {str(e)}', 'error')
            return redirect(url_for('hotel_details', hotel_id=hotel_id))
    
    return redirect(url_for('hotel_details', hotel_id=hotel_id))

# View booking receipt
@app.route('/booking-receipt/<int:booking_id>')
def booking_receipt(booking_id):
    if 'loggedin' not in session:
        flash('Please login to view booking receipt!', 'error')
        return redirect(url_for('login'))
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT b.*, h.name as hotel_name, h.city, h.region,
                   u.username, u.email, c.symbol as currency_symbol, c.currency_name
            FROM bookings b
            JOIN hotels h ON b.hotel_id = h.id
            JOIN users u ON b.user_id = u.id
            LEFT JOIN currencies c ON b.currency_code = c.currency_code
            WHERE b.id = %s AND b.user_id = %s
        """, (booking_id, session['id']))
        
        booking = cursor.fetchone()
        
        if not booking:
            flash('Booking not found!', 'error')
            cursor.close()
            db.close()
            return redirect(url_for('dashboard') + '#bookings')
        
        cursor.execute("""
            SELECT br.*, rt.type_name as room_type
            FROM booking_rooms br
            JOIN room_types rt ON br.room_type_id = rt.id
            WHERE br.booking_id = %s
        """, (booking_id,))
        
        rooms = cursor.fetchall()
        
        cursor.close()
        db.close()
        
        return render_template('booking_receipt.html', booking=booking, rooms=rooms)
    
    flash('Database connection failed!', 'error')
    return redirect(url_for('dashboard') + '#bookings')

# Download booking receipt as PDF
@app.route('/download-receipt/<int:booking_id>')
def download_receipt(booking_id):
    if 'loggedin' not in session:
        flash('Please login to download receipt!', 'error')
        return redirect(url_for('login'))
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT b.*, h.name as hotel_name, h.city, h.region,
                   u.username, u.email, c.symbol as currency_symbol, c.currency_name
            FROM bookings b
            JOIN hotels h ON b.hotel_id = h.id
            JOIN users u ON b.user_id = u.id
            LEFT JOIN currencies c ON b.currency_code = c.currency_code
            WHERE b.id = %s AND b.user_id = %s
        """, (booking_id, session['id']))
        
        booking = cursor.fetchone()
        
        if not booking:
            flash('Booking not found!', 'error')
            cursor.close()
            db.close()
            return redirect(url_for('dashboard') + '#bookings')
        
        cursor.execute("""
            SELECT br.*, rt.type_name as room_type
            FROM booking_rooms br
            JOIN room_types rt ON br.room_type_id = rt.id
            WHERE br.booking_id = %s
        """, (booking_id,))
        
        rooms = cursor.fetchall()
        
        cursor.close()
        db.close()
        
        # Generate PDF
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=30)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#2c5f7c'),
            spaceAfter=5,
            alignment=TA_CENTER
        )
        
        # Title
        elements.append(Paragraph("World Hotels - Booking Confirmation", title_style))
        elements.append(Spacer(1, 8))
        
        # All booking details in one compact table
        currency_symbol = booking['currency_symbol'] if booking['currency_symbol'] else '£'
        room_type = rooms[0]['room_type'] if rooms else 'N/A'
        
        booking_data = [
            ['Booking Reference:', booking['booking_reference']],
            ['Guest Name:', booking['username']],
            ['Hotel:', booking['hotel_name']],
            ['Location:', f"{booking['city']}, {booking['region']}"],
            ['Room Type:', room_type + ' Room'],
            ['Check-in:', booking['check_in_date'].strftime('%B %d, %Y')],
            ['Check-out:', booking['check_out_date'].strftime('%B %d, %Y')],
            ['Number of Nights:', str(booking['number_of_nights'])],
            ['Total Price:', f"{currency_symbol}{booking['total_price']:.2f} {booking['currency_code'] or 'GBP'}"]
        ]
        
        booking_table = Table(booking_data, colWidths=[2.2*inch, 4*inch])
        booking_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f5f5')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(booking_table)
        elements.append(Spacer(1, 12))
        
        # Footer
        elements.append(Paragraph("Thank you for choosing World Hotels!", styles['Normal']))
        
        # Build PDF
        doc.build(elements)
        
        # FileResponse
        buffer.seek(0)
        response = make_response(buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=booking_{booking["booking_reference"]}.pdf'
        
        return response
    
    flash('Database connection failed!', 'error')
    return redirect(url_for('dashboard') + '#bookings')

# Cancel a booking
@app.route('/cancel-booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    if 'loggedin' not in session:
        flash('Please login to cancel booking!', 'error')
        return redirect(url_for('login'))
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT * FROM bookings 
            WHERE id = %s AND user_id = %s AND booking_status = 'confirmed'
        """, (booking_id, session['id']))
        
        booking = cursor.fetchone()
        
        if not booking:
            flash('Booking not found or already cancelled!', 'error')
            cursor.close()
            db.close()
            return redirect(url_for('dashboard') + '#bookings')
        
        cursor.execute("""
            UPDATE bookings 
            SET booking_status = 'cancelled'
            WHERE id = %s
        """, (booking_id,))
        
        db.commit()
        cursor.close()
        db.close()
        
        flash('Booking cancelled successfully!', 'success')
        
        return redirect(url_for('dashboard') + '#bookings')
    
    flash('Database connection failed!', 'error')
    return redirect(url_for('dashboard') + '#bookings')

# Admin dashboard
@app.route('/admin')
@admin_required
def admin_dashboard():
    db = get_db_connection()
    stats = {}
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) as count FROM hotels")
        stats['hotels'] = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM bookings")
        stats['bookings'] = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'user'")
        stats['users'] = cursor.fetchone()['count']
        
        cursor.execute("SELECT SUM(total_price) as revenue FROM bookings WHERE booking_status = 'confirmed'")
        res = cursor.fetchone()
        stats['revenue'] = res['revenue'] if res and res['revenue'] else 0
        
        cursor.execute("""
            SELECT b.*, u.username, h.name as hotel_name 
            FROM bookings b 
            JOIN users u ON b.user_id = u.id 
            JOIN hotels h ON b.hotel_id = h.id 
            ORDER BY b.booking_date DESC LIMIT 5
        """)
        recent_bookings = cursor.fetchall()
        
        cursor.execute("SELECT username, email, role, created_at, profile_picture FROM users WHERE id = %s", (session['id'],))
        user = cursor.fetchone()
        
        cursor.close()
        db.close()
        return render_template('admin/dashboard.html', stats=stats, recent_bookings=recent_bookings, user=user, active_page='dashboard')
    return "Database error"

# Admin hotels management
@app.route('/admin/hotels')
@admin_required
def admin_hotels():
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM hotels")
        hotels = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template('admin/hotels.html', hotels=hotels, active_page='hotels')
    return "Database error"

# Admin add new hotel
@app.route('/admin/hotels/add', methods=['GET', 'POST'])
@admin_required
def admin_add_hotel():
    if request.method == 'POST':
        name = request.form['name']
        city = request.form['city']
        region = request.form['region']
        total_rooms = request.form['total_rooms']
        peak_price = request.form['peak_price']
        off_price = request.form['off_price']
        description = request.form['description']
        
        db = get_db_connection()
        if db:
            cursor = db.cursor()
            cursor.execute("""
                INSERT INTO hotels (name, city, region, total_rooms, peak_season_price, off_season_price, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (name, city, region, total_rooms, peak_price, off_price, description))
            
            db.commit()
            cursor.close()
            db.close()
            flash('Hotel added successfully', 'success')
            return redirect(url_for('admin_hotels'))
            
    return render_template('admin/add_hotel.html', active_page='hotels')

# Admin edit hotel
@app.route('/admin/hotels/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_hotel(id):
    db = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        city = request.form['city']
        region = request.form['region']
        total_rooms = request.form['total_rooms']
        peak_price = request.form['peak_price']
        off_price = request.form['off_price']
        description = request.form['description']
        
        if db:
            cursor = db.cursor()
            cursor.execute("""
                UPDATE hotels 
                SET name=%s, city=%s, region=%s, total_rooms=%s, peak_season_price=%s, off_season_price=%s, description=%s
                WHERE id=%s
            """, (name, city, region, total_rooms, peak_price, off_price, description, id))
            db.commit()
            cursor.close()
            db.close()
            flash('Hotel updated successfully', 'success')
            return redirect(url_for('admin_hotels'))
            
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM hotels WHERE id = %s", (id,))
        hotel = cursor.fetchone()
        cursor.close()
        db.close()
        return render_template('admin/edit_hotel.html', hotel=hotel, active_page='hotels')
    return "Database error"

# Admin delete hotel
@app.route('/admin/hotels/delete/<int:id>')
@admin_required
def admin_delete_hotel(id):
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        cursor.execute("DELETE FROM hotels WHERE id = %s", (id,))
        db.commit()
        cursor.close()
        db.close()
        flash('Hotel deleted successfully', 'success')
    return redirect(url_for('admin_hotels'))

# Admin bookings management
@app.route('/admin/bookings')
@admin_required
def admin_bookings():
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT b.*, u.username, h.name as hotel_name 
            FROM bookings b 
            JOIN users u ON b.user_id = u.id 
            JOIN hotels h ON b.hotel_id = h.id 
            ORDER BY b.booking_date DESC
        """)
        bookings = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template('admin/bookings.html', bookings=bookings, active_page='bookings')
        
    return "Database error"

# Admin cancel booking
@app.route('/admin/bookings/cancel/<int:id>')
@admin_required
def admin_cancel_booking(id):
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        cursor.execute("UPDATE bookings SET booking_status = 'cancelled' WHERE id = %s", (id,))
        db.commit()
        cursor.close()
        db.close()
        flash('Booking cancelled by Admin', 'warning')
    return redirect(url_for('admin_bookings'))

# Admin users management
@app.route('/admin/users')
@admin_required
def admin_users():
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
        users = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template('admin/users.html', users=users, active_page='users')
    return "Database error"

# Admin edit user
@app.route('/admin/users/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_user(id):
    db = get_db_connection()
    msg = ''
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        role = request.form['role']
        password = request.form.get('password') # Optional
        
        if db:
            cursor = db.cursor()
            
            cursor.execute("SELECT id FROM users WHERE (username = %s OR email = %s) AND id != %s", (username, email, id))
            existing = cursor.fetchone()
            
            if existing:
                flash('Username or Email already exists for another user!', 'error')
            else:
                if password:
                    hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
                    cursor.execute("""
                        UPDATE users 
                        SET username=%s, email=%s, role=%s, password=%s 
                        WHERE id=%s
                    """, (username, email, role, hashed_password, id))
                else:
                    cursor.execute("""
                        UPDATE users 
                        SET username=%s, email=%s, role=%s 
                        WHERE id=%s
                    """, (username, email, role, id))
                
                db.commit()
                flash('User updated successfully', 'success')
                cursor.close()
                db.close()
                return redirect(url_for('admin_users'))
            
            cursor.close()
    
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE id = %s", (id,))
        user_data = cursor.fetchone()
        cursor.close()
        db.close()
        if user_data:
            return render_template('admin/edit_user.html', user=user_data, active_page='users')
            
    return redirect(url_for('admin_users'))

# Admin delete user
@app.route('/admin/users/delete/<int:id>')
@admin_required
def admin_delete_user(id):
    if id == session.get('id'):
        flash('You cannot delete your own account!', 'error')
        return redirect(url_for('admin_users'))
        
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (id,))
        db.commit()
        cursor.close()
        db.close()
        flash('User deleted successfully', 'success')
    return redirect(url_for('admin_users'))

# Admin currencies management
@app.route('/admin/currencies')
@admin_required
def admin_currencies():
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM currencies ORDER BY currency_code")
        currencies = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template('admin/currencies.html', currencies=currencies, active_page='currencies')
    return "Database error"

# Admin exchange rates management
@app.route('/admin/exchange-rates')
@admin_required
def admin_exchange_rates():
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT er.*, u.username as created_by_name
            FROM exchange_rates er
            LEFT JOIN users u ON er.created_by = u.id
            ORDER BY er.from_currency, er.to_currency
        """)
        rates = cursor.fetchall()
        
        cursor.execute("SELECT currency_code, symbol FROM currencies WHERE is_active = TRUE ORDER BY currency_code")
        currencies = cursor.fetchall()
        
        cursor.close()
        db.close()
        return render_template('admin/exchange_rates.html', rates=rates, currencies=currencies, active_page='currencies')
    return "Database error"

# Admin add/update currency
@app.route('/admin/currencies/save', methods=['POST'])
@admin_required
def admin_save_currency():
    currency_code = request.form['currency_code'].upper()
    currency_name = request.form['currency_name']
    symbol = request.form['symbol']
    is_active = request.form.get('is_active') == 'on'
    
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM currencies WHERE currency_code = %s", (currency_code,))
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute("""
                UPDATE currencies 
                SET currency_name = %s, symbol = %s, is_active = %s
                WHERE currency_code = %s
            """, (currency_name, symbol, is_active, currency_code))
            flash('Currency updated successfully', 'success')
        else:
            cursor.execute("""
                INSERT INTO currencies (currency_code, currency_name, symbol, is_active)
                VALUES (%s, %s, %s, %s)
            """, (currency_code, currency_name, symbol, is_active))
            flash('Currency added successfully', 'success')
        
        db.commit()
        cursor.close()
        db.close()
    
    return redirect(url_for('admin_currencies'))

# Admin update exchange rate
@app.route('/admin/exchange-rates/update', methods=['POST'])
@admin_required
def admin_update_exchange_rate():
    from_currency = request.form['from_currency']
    to_currency = request.form['to_currency']
    rate = request.form['rate']
    
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        
        # Check if rate exists
        cursor.execute("""
            SELECT id FROM exchange_rates 
            WHERE from_currency = %s AND to_currency = %s
        """, (from_currency, to_currency))
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute("""
                UPDATE exchange_rates 
                SET rate = %s, effective_from = NOW(), created_by = %s
                WHERE from_currency = %s AND to_currency = %s
            """, (rate, session['id'], from_currency, to_currency))
            flash('Exchange rate updated successfully', 'success')
        else:
            cursor.execute("""
                INSERT INTO exchange_rates (from_currency, to_currency, rate, effective_from, created_by)
                VALUES (%s, %s, %s, NOW(), %s)
            """, (from_currency, to_currency, rate, session['id']))
            flash('Exchange rate added successfully', 'success')
        
        db.commit()
        cursor.close()
        db.close()
    
    return redirect(url_for('admin_exchange_rates'))

