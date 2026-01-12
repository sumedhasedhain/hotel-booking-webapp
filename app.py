from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from datetime import datetime, timedelta
import random
import string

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
    db = get_db_connection()
    hotels = []
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM hotels LIMIT 6")
        hotels = cursor.fetchall()
        cursor.close()
        db.close()
    return render_template("index.html", hotels=hotels)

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
        db = get_db_connection()
        if db:
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT username, email, role, created_at FROM users WHERE id = %s", (session['id'],))
            user = cursor.fetchone()
            
            # Get user's bookings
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
    
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        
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
        flash('Database connection failed!', 'error')
        return redirect(url_for('dashboard'))

# Privacy Policy page
@app.route('/privacy-policy')
def privacy_policy():
    return render_template("privacy_policy.html")

# Hotels listing page with search
@app.route('/hotels')
def hotels():
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        # Get search parameters
        city = request.args.get('city', '')
        check_in = request.args.get('check_in', '')
        check_out = request.args.get('check_out', '')
        room_type = request.args.get('room_type', '')
        guests = request.args.get('guests', 1, type=int)
        
        # Base query
        query = "SELECT * FROM hotels WHERE 1=1"
        params = []
        
        if city:
            query += " AND city LIKE %s"
            params.append(f"%{city}%")
        
        cursor.execute(query, params)
        hotels_list = cursor.fetchall()
        
        # Get all unique cities for filter
        cursor.execute("SELECT DISTINCT city FROM hotels ORDER BY city")
        cities = [row['city'] for row in cursor.fetchall()]
        
        cursor.close()
        db.close()
        
        return render_template("hotels.html", 
                             hotels=hotels_list, 
                             cities=cities,
                             search_params={
                                 'city': city,
                                 'check_in': check_in,
                                 'check_out': check_out,
                                 'room_type': room_type,
                                 'guests': guests
                             })
    return render_template("hotels.html", hotels=[], cities=[])


# Hotel details with availability check
@app.route('/hotel/<int:hotel_id>')
def hotel_details(hotel_id):
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        # Get hotel details
        cursor.execute("SELECT * FROM hotels WHERE id = %s", (hotel_id,))
        hotel = cursor.fetchone()
        
        if not hotel:
            cursor.close()
            db.close()
            flash('Hotel not found!', 'error')
            return redirect(url_for('hotels'))
        
        # Get room types with counts - all rooms are available by default
        cursor.execute("""
            SELECT rt.*, COUNT(r.id) as available_rooms
            FROM room_types rt
            LEFT JOIN rooms r ON rt.id = r.room_type_id AND r.hotel_id = %s
            GROUP BY rt.id
        """, (hotel_id,))
        room_types = cursor.fetchall()
        
        cursor.close()
        db.close()
        
        # Calculate min and max booking dates
        today = datetime.now().date()
        min_date = (today + timedelta(days=1)).isoformat()
        max_date = (today + timedelta(days=90)).isoformat()
        min_checkout_date = (today + timedelta(days=2)).isoformat()
        
        return render_template("hotel_details.html", hotel=hotel, room_types=room_types, 
                             min_date=min_date, max_date=max_date, min_checkout_date=min_checkout_date)
    
    flash('Database connection failed!', 'error')
    return redirect(url_for('hotels'))

# Helper function to check if date is peak season
def is_peak_season(check_in_date):
    month = check_in_date.month
    # Peak: April-August (4-8) and November-December (11-12)
    return month in [4, 5, 6, 7, 8, 11, 12]

# Helper function to calculate advance booking discount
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

# Helper function to generate booking reference
def generate_booking_reference():
    return 'WH' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

# Create booking
@app.route('/book/<int:hotel_id>', methods=['GET', 'POST'])
def book_hotel(hotel_id):
    if 'loggedin' not in session:
        flash('Please login to make a booking!', 'error')
        return redirect(url_for('login'))
    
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
            
            # Check if booking is within 3 months advance
            days_advance = (check_in - today).days
            if days_advance > 90:
                flash('Bookings can only be made up to 3 months in advance!', 'error')
                return redirect(url_for('hotel_details', hotel_id=hotel_id))
            
            db = get_db_connection()
            if db:
                cursor = db.cursor(dictionary=True)
                
                # Get hotel details
                cursor.execute("SELECT * FROM hotels WHERE id = %s", (hotel_id,))
                hotel = cursor.fetchone()
                
                # Get room type details
                cursor.execute("SELECT * FROM room_types WHERE id = %s", (room_type_id,))
                room_type = cursor.fetchone()
                
                # Check guest count vs room capacity
                if number_of_guests > room_type['max_guests']:
                    flash(f"{room_type['type_name']} room can accommodate maximum {room_type['max_guests']} guests!", 'error')
                    cursor.close()
                    db.close()
                    return redirect(url_for('hotel_details', hotel_id=hotel_id))
                
                # Find available room
                cursor.execute("""
                    SELECT r.* FROM rooms r
                    WHERE r.hotel_id = %s AND r.room_type_id = %s AND r.status = 'available'
                    AND r.id NOT IN (
                        SELECT br.room_id FROM booking_rooms br
                        JOIN bookings b ON br.booking_id = b.id
                        WHERE b.booking_status = 'confirmed'
                        AND NOT (b.check_out_date <= %s OR b.check_in_date >= %s)
                    )
                    LIMIT 1
                """, (hotel_id, room_type_id, check_in, check_out))
                
                available_room = cursor.fetchone()
                
                if not available_room:
                    flash('No rooms available for selected dates!', 'error')
                    cursor.close()
                    db.close()
                    return redirect(url_for('hotel_details', hotel_id=hotel_id))
                
                # Calculate pricing
                # Base price per night (peak or off-peak)
                base_price = float(hotel['peak_season_price'] if is_peak_season(check_in) else hotel['off_season_price'])
                
                # Room type multiplier
                room_price_per_night = base_price * float(room_type['price_multiplier'])
                
                # Extra guest charge (10% for 2nd guest in Double room)
                extra_guest_charge = 0
                if room_type['type_name'] == 'Double' and number_of_guests == 2:
                    extra_guest_charge = base_price * 0.10 * number_of_nights
                
                # Total price for all nights
                total_room_price = (room_price_per_night * number_of_nights) + extra_guest_charge
                
                # Advance booking discount
                discount_percent = calculate_advance_discount(check_in)
                discount_amount = total_room_price * (discount_percent / 100)
                final_price = total_room_price - discount_amount
                
                # Generate booking reference
                booking_reference = generate_booking_reference()
                
                # Create booking
                cursor.execute("""
                    INSERT INTO bookings 
                    (booking_reference, user_id, hotel_id, check_in_date, check_out_date, 
                     number_of_guests, number_of_nights, total_price, advance_discount_percent, 
                     discount_amount, final_price)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (booking_reference, session['id'], hotel_id, check_in, check_out,
                       number_of_guests, number_of_nights, total_room_price, discount_percent,
                       discount_amount, final_price))
                
                booking_id = cursor.lastrowid
                
                # Create booking room entry
                cursor.execute("""
                    INSERT INTO booking_rooms 
                    (booking_id, room_id, room_type, number_of_guests, room_price, 
                     extra_guest_charge, total_room_price)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (booking_id, available_room['id'], room_type['type_name'], 
                       number_of_guests, room_price_per_night, extra_guest_charge, total_room_price))
                
                db.commit()
                cursor.close()
                db.close()
                
                flash('Booking created successfully!', 'success')
                return redirect(url_for('booking_receipt', booking_id=booking_id))
                
        except Exception as e:
            print(f"Booking error: {str(e)}")  # Debug logging
            import traceback
            traceback.print_exc()  # Print full traceback
            flash(f'Error creating booking: {str(e)}', 'error')
            return redirect(url_for('hotel_details', hotel_id=hotel_id))
    
    # GET request - show booking form
    return redirect(url_for('hotel_details', hotel_id=hotel_id))

# Booking receipt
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
                   u.username, u.email
            FROM bookings b
            JOIN hotels h ON b.hotel_id = h.id
            JOIN users u ON b.user_id = u.id
            WHERE b.id = %s AND b.user_id = %s
        """, (booking_id, session['id']))
        
        booking = cursor.fetchone()
        
        if not booking:
            flash('Booking not found!', 'error')
            cursor.close()
            db.close()
            return redirect(url_for('dashboard') + '#bookings')
        
        # Get room details
        cursor.execute("""
            SELECT br.*, r.room_number
            FROM booking_rooms br
            JOIN rooms r ON br.room_id = r.id
            WHERE br.booking_id = %s
        """, (booking_id,))
        
        rooms = cursor.fetchall()
        
        cursor.close()
        db.close()
        
        return render_template('booking_receipt.html', booking=booking, rooms=rooms)
    
    flash('Database connection failed!', 'error')
    return redirect(url_for('dashboard') + '#bookings')

# Cancel booking
@app.route('/cancel-booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    if 'loggedin' not in session:
        flash('Please login to cancel booking!', 'error')
        return redirect(url_for('login'))
    
    db = get_db_connection()
    if db:
        cursor = db.cursor(dictionary=True)
        
        # Get booking details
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
        
        # Calculate cancellation charges
        today = datetime.now().date()
        check_in_date = booking['check_in_date']
        days_until_checkin = (check_in_date - today).days
        
        cancellation_charge = 0
        if days_until_checkin < 30:
            # 100% charge
            cancellation_charge = booking['final_price']
        elif days_until_checkin >= 30 and days_until_checkin < 60:
            # 50% charge
            cancellation_charge = booking['final_price'] * 0.50
        # else: No charge (60+ days)
        
        # Update booking status
        cursor.execute("""
            UPDATE bookings 
            SET booking_status = 'cancelled', 
                cancellation_charge = %s,
                cancelled_at = NOW()
            WHERE id = %s
        """, (cancellation_charge, booking_id))
        
        db.commit()
        cursor.close()
        db.close()
        
        if cancellation_charge > 0:
            flash(f'Booking cancelled. Cancellation charge: £{cancellation_charge:.2f}', 'warning')
        else:
            flash('Booking cancelled successfully with no charges!', 'success')
        
        return redirect(url_for('dashboard') + '#bookings')
    
    flash('Database connection failed!', 'error')
    return redirect(url_for('dashboard') + '#bookings')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
