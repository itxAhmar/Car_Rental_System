"""
app.py - Main Flask Application
Car Rental Management System
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
from models import UserModel, CarModel, BookingModel, init_db
import os

app = Flask(__name__)
app.secret_key = 'car_rental_secret_key_2024'

# Initialize database on startup
with app.app_context():
    init_db()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first!', 'warning')
            return redirect(url_for('login'))
        if not session.get('is_admin'):
            flash('Admin access required!', 'danger')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated


def calculate_booking_cost(price_per_day, days):
    """Polymorphism concept applied - cost calculation"""
    subtotal = price_per_day * days
    discount = 0
    if days >= 7:
        discount = subtotal * 0.15
    elif days >= 3:
        discount = subtotal * 0.05
    tax = (subtotal - discount) * 0.05
    total = subtotal - discount + tax
    return {
        'subtotal': round(subtotal, 2),
        'discount': round(discount, 2),
        'tax': round(tax, 2),
        'total': round(total, 2)
    }


# ============================================================
# PUBLIC ROUTES
# ============================================================

@app.route('/')
def index():
    cars = CarModel.get_all(available_only=True)[:6]  # Show 6 on homepage
    return render_template('index.html', cars=cars)


@app.route('/cars')
def cars():
    car_type = request.args.get('type', '')
    all_cars = CarModel.get_all()
    if car_type:
        all_cars = [c for c in all_cars if c['car_type'] == car_type]
    return render_template('cars.html', cars=all_cars, selected_type=car_type)


# ============================================================
# AUTH ROUTES
# ============================================================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('user_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()

        if not all([username, email, password]):
            flash('All fields are required!', 'danger')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters!', 'danger')
            return render_template('register.html')

        existing = UserModel.find_by_email(email)
        if existing:
            flash('Email already registered!', 'danger')
            return render_template('register.html')

        hashed = generate_password_hash(password)
        user = UserModel(username=username, email=email, password_hash=hashed, phone=phone)
        if user.save():
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed! Try again.', 'danger')

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        if session.get('is_admin'):
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('user_dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        user = UserModel.find_by_email(email)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['email'] = user['email']
            session['is_admin'] = bool(user['is_admin'])

            flash(f"Welcome back, {user['username']}!", 'success')
            if user['is_admin']:
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid email or password!', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('index'))


# ============================================================
# USER ROUTES
# ============================================================

@app.route('/dashboard')
@login_required
def user_dashboard():
    user = UserModel.find_by_id(session['user_id'])
    bookings = BookingModel.get_user_bookings(session['user_id'])
    return render_template('user_dashboard.html', user=user, bookings=bookings)


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = UserModel.find_by_id(session['user_id'])

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        phone = request.form.get('phone', '').strip()

        if username:
            u = UserModel(
                user_id=user['user_id'],
                username=username,
                email=user['email'],
                password_hash=user['password_hash'],
                phone=phone
            )
            if u.save():
                session['username'] = username
                flash('Profile updated!', 'success')
            else:
                flash('Update failed!', 'danger')

    user = UserModel.find_by_id(session['user_id'])
    return render_template('profile.html', user=user)


@app.route('/booking/<int:car_id>', methods=['GET', 'POST'])
@login_required
def booking(car_id):
    car = CarModel.find_by_id(car_id)
    if not car:
        flash('Car not found!', 'danger')
        return redirect(url_for('cars'))

    if not car['is_available']:
        flash('This car is not available!', 'warning')
        return redirect(url_for('cars'))

    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        pickup_location = request.form.get('pickup_location', '').strip()

        if not all([start_date, end_date, pickup_location]):
            flash('All fields required!', 'danger')
            return render_template('booking.html', car=car, now_date=date.today().strftime('%Y-%m-%d'))

        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()

            if start < date.today():
                flash('Start date cannot be in the past!', 'danger')
                return render_template('booking.html', car=car, now_date=date.today().strftime('%Y-%m-%d'))

            if end <= start:
                flash('End date must be after start date!', 'danger')
                return render_template('booking.html', car=car, now_date=date.today().strftime('%Y-%m-%d'))

            days = (end - start).days
            cost = calculate_booking_cost(car['price_per_day'], days)

            booking_obj = BookingModel(
                user_id=session['user_id'],
                car_id=car_id,
                start_date=start_date,
                end_date=end_date,
                pickup_location=pickup_location,
                total_days=days,
                total_amount=cost['total'],
                status='confirmed'
            )

            if booking_obj.save():
                CarModel.update_availability(car_id, 0)
                flash(f'Booking confirmed! Total: PKR {cost["total"]:,.0f}', 'success')
                return redirect(url_for('user_dashboard'))
            else:
                flash('Booking failed! Try again.', 'danger')

        except ValueError:
            flash('Invalid date format!', 'danger')

    return render_template('booking.html', car=car, now_date=date.today().strftime('%Y-%m-%d'))


@app.route('/calculate_cost')
def calculate_cost():
    """AJAX endpoint for real-time cost calculation"""
    car_id = request.args.get('car_id', type=int)
    days = request.args.get('days', type=int)

    if not car_id or not days or days <= 0:
        return jsonify({'error': 'Invalid parameters'})

    car = CarModel.find_by_id(car_id)
    if not car:
        return jsonify({'error': 'Car not found'})

    cost = calculate_booking_cost(car['price_per_day'], days)
    return jsonify(cost)


@app.route('/cancel_booking/<int:booking_id>')
@login_required
def cancel_booking(booking_id):
    bookings = BookingModel.get_user_bookings(session['user_id'])
    user_booking_ids = [b['booking_id'] for b in bookings]

    if booking_id not in user_booking_ids:
        flash('Booking not found!', 'danger')
        return redirect(url_for('user_dashboard'))

    # Get car_id from this booking
    conn = __import__('sqlite3').connect(
        os.path.join(os.path.dirname(__file__), 'database.db')
    )
    row = conn.execute("SELECT car_id, status FROM bookings WHERE booking_id=?", (booking_id,)).fetchone()
    conn.close()

    if row and row[1] != 'cancelled':
        BookingModel.update_status(booking_id, 'cancelled')
        CarModel.update_availability(row[0], 1)
        flash('Booking cancelled!', 'info')
    else:
        flash('Cannot cancel this booking!', 'warning')

    return redirect(url_for('user_dashboard'))


# ============================================================
# ADMIN ROUTES
# ============================================================

@app.route('/admin')
@admin_required
def admin_dashboard():
    stats = {
        'total_users': UserModel.count(),
        'total_cars': CarModel.count(),
        'available_cars': CarModel.count_available(),
        'total_bookings': BookingModel.count(),
        'total_revenue': BookingModel.total_revenue()
    }
    recent_bookings = BookingModel.get_all_bookings()[:10]
    return render_template('admin_dashboard.html', stats=stats, bookings=recent_bookings)


@app.route('/admin/cars')
@admin_required
def admin_cars():
    cars = CarModel.get_all()
    return render_template('cars.html', cars=cars, admin_view=True)


@app.route('/admin/add_car', methods=['GET', 'POST'])
@admin_required
def add_car():
    if request.method == 'POST':
        car = CarModel(
            brand=request.form.get('brand', '').strip(),
            model=request.form.get('model', '').strip(),
            year=int(request.form.get('year', 2024)),
            car_type=request.form.get('car_type', 'Sedan'),
            price_per_day=float(request.form.get('price_per_day', 0)),
            fuel_type=request.form.get('fuel_type', 'Petrol'),
            seats=int(request.form.get('seats', 5)),
            transmission=request.form.get('transmission', 'Automatic'),
            description=request.form.get('description', '').strip(),
            image_file=request.form.get('image_file', 'car1.jpg').strip()
        )
        if car.save():
            flash('Car added successfully!', 'success')
        else:
            flash('Failed to add car!', 'danger')
        return redirect(url_for('admin_dashboard'))

    return render_template('admin_dashboard.html',
                           show_add_car=True,
                           stats={
                               'total_users': UserModel.count(),
                               'total_cars': CarModel.count(),
                               'available_cars': CarModel.count_available(),
                               'total_bookings': BookingModel.count(),
                               'total_revenue': BookingModel.total_revenue()
                           },
                           bookings=BookingModel.get_all_bookings()[:10])


@app.route('/admin/delete_car/<int:car_id>')
@admin_required
def delete_car(car_id):
    car = CarModel.find_by_id(car_id)
    if car:
        c = CarModel(**{k: car[k] for k in car}, car_id=car['car_id'])
        c.delete()
        flash('Car deleted!', 'info')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/toggle_car/<int:car_id>')
@admin_required
def toggle_car(car_id):
    car = CarModel.find_by_id(car_id)
    if car:
        CarModel.update_availability(car_id, 0 if car['is_available'] else 1)
        flash('Car availability updated!', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/update_booking/<int:booking_id>/<status>')
@admin_required
def update_booking_status(booking_id, status):
    if status in ['confirmed', 'cancelled', 'completed', 'pending']:
        BookingModel.update_status(booking_id, status)
        flash(f'Booking status updated to {status}!', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/users')
@admin_required
def admin_users():
    users = UserModel.get_all()
    return render_template('admin_dashboard.html',
                           show_users=True,
                           users=users,
                           stats={
                               'total_users': UserModel.count(),
                               'total_cars': CarModel.count(),
                               'available_cars': CarModel.count_available(),
                               'total_bookings': BookingModel.count(),
                               'total_revenue': BookingModel.total_revenue()
                           },
                           bookings=BookingModel.get_all_bookings()[:10])


@app.route('/admin/make_admin/<int:user_id>')
@admin_required
def make_admin(user_id):
    user_data = UserModel.find_by_id(user_id)
    if user_data:
        conn = __import__('sqlite3').connect(
            os.path.join(os.path.dirname(__file__), 'database.db')
        )
        new_status = 0 if user_data['is_admin'] else 1
        conn.execute("UPDATE users SET is_admin=? WHERE user_id=?", (new_status, user_id))
        conn.commit()
        conn.close()
        flash('User role updated!', 'success')
    return redirect(url_for('admin_users'))


# ============================================================
# FIRST ADMIN SETUP (run once)
# ============================================================

def create_admin():
    """Create default admin account"""
    import sqlite3 as sq
    conn = sq.connect(os.path.join(os.path.dirname(__file__), 'database.db'))
    existing = conn.execute("SELECT * FROM users WHERE email='admin@carrental.com'").fetchone()
    if not existing:
        hashed = generate_password_hash('admin123')
        conn.execute(
            "INSERT INTO users (username, email, password_hash, is_admin, created_at) VALUES (?,?,?,?,?)",
            ('Admin', 'admin@carrental.com', hashed, 1, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )
        conn.commit()
        print("✅ Admin created: admin@carrental.com / admin123")
    conn.close()


# ============================================================
# RUN APP
# ============================================================

if __name__ == '__main__':
    init_db()
    create_admin()
    print("🚗 Car Rental System Started!")
    print("🔑 Admin Login: admin@carrental.com / admin123")
    print("🌐 Open: http://127.0.0.1:5000")
    app.run(debug=True)
