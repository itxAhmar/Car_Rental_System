"""
models.py - Database Models with OOP
Car Rental Management System
"""

import sqlite3
from datetime import datetime, date
from abc import ABC, abstractmethod
import os

def db_path():
    return os.environ.get('DATABASE_PATH') or os.path.join(
        os.path.dirname(__file__), 'database.db')


DB_PATH = db_path()  # kept for compatibility; prefer db_path()


# ============================================================
# ABSTRACT BASE CLASS
# ============================================================

class BaseModel(ABC):
    """Abstract base class for all models"""

    @abstractmethod
    def save(self):
        pass

    @abstractmethod
    def delete(self):
        pass

    @staticmethod
    def get_connection():
        conn = sqlite3.connect(db_path(), timeout=10)
        conn.row_factory = sqlite3.Row
        return conn


# ============================================================
# USER MODEL
# ============================================================

class UserModel(BaseModel):

    def __init__(self, username, email, password_hash, is_admin=0,
                 user_id=None, created_at=None, phone=None):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.__password_hash = password_hash   # Encapsulated
        self.is_admin = is_admin
        self.phone = phone
        self.created_at = created_at or datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def get_password_hash(self):
        return self.__password_hash

    def save(self):
        conn = self.get_connection()
        try:
            if self.user_id is None:
                conn.execute(
                    "INSERT INTO users (username, email, password_hash, is_admin, phone, created_at) VALUES (?,?,?,?,?,?)",
                    (self.username, self.email, self.__password_hash, self.is_admin, self.phone, self.created_at)
                )
            else:
                conn.execute(
                    "UPDATE users SET username=?, email=?, phone=? WHERE user_id=?",
                    (self.username, self.email, self.phone, self.user_id)
                )
            conn.commit()
            return True
        except Exception as e:
            print(f"Error saving user: {e}")
            return False
        finally:
            conn.close()

    def delete(self):
        if self.user_id:
            conn = self.get_connection()
            conn.execute("DELETE FROM users WHERE user_id=?", (self.user_id,))
            conn.commit()
            conn.close()

    @staticmethod
    def find_by_email(email):
        conn = BaseModel.get_connection()
        row = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    @staticmethod
    def find_by_id(user_id):
        conn = BaseModel.get_connection()
        row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    @staticmethod
    def get_all():
        conn = BaseModel.get_connection()
        rows = conn.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def count():
        conn = BaseModel.get_connection()
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        conn.close()
        return count


# ============================================================
# CAR MODEL
# ============================================================

class CarModel(BaseModel):

    def __init__(self, brand, model, year, car_type, price_per_day,
                 fuel_type, seats, transmission, description, image_file,
                 car_id=None, is_available=1, added_at=None):
        self.car_id = car_id
        self.brand = brand
        self.model = model
        self.year = year
        self.car_type = car_type
        self.__price_per_day = price_per_day   # Encapsulated
        self.fuel_type = fuel_type
        self.seats = seats
        self.transmission = transmission
        self.description = description
        self.image_file = image_file
        self.is_available = is_available
        self.added_at = added_at or datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def get_price(self):
        return self.__price_per_day

    def set_price(self, price):
        if price > 0:
            self.__price_per_day = price
            return True
        return False

    def save(self):
        conn = self.get_connection()
        try:
            if self.car_id is None:
                conn.execute(
                    """INSERT INTO cars 
                    (brand, model, year, car_type, price_per_day, fuel_type, seats, 
                     transmission, description, image_file, is_available, added_at) 
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (self.brand, self.model, self.year, self.car_type,
                     self.__price_per_day, self.fuel_type, self.seats,
                     self.transmission, self.description, self.image_file,
                     self.is_available, self.added_at)
                )
            else:
                conn.execute(
                    """UPDATE cars SET brand=?, model=?, year=?, car_type=?, 
                    price_per_day=?, fuel_type=?, seats=?, transmission=?, 
                    description=?, image_file=?, is_available=? WHERE car_id=?""",
                    (self.brand, self.model, self.year, self.car_type,
                     self.__price_per_day, self.fuel_type, self.seats,
                     self.transmission, self.description, self.image_file,
                     self.is_available, self.car_id)
                )
            conn.commit()
            return True
        except Exception as e:
            print(f"Error saving car: {e}")
            return False
        finally:
            conn.close()

    def delete(self):
        if self.car_id:
            conn = self.get_connection()
            conn.execute("DELETE FROM cars WHERE car_id=?", (self.car_id,))
            conn.commit()
            conn.close()

    @staticmethod
    def get_all(available_only=False):
        conn = BaseModel.get_connection()
        if available_only:
            rows = conn.execute("SELECT * FROM cars WHERE is_available=1 ORDER BY brand").fetchall()
        else:
            rows = conn.execute("SELECT * FROM cars ORDER BY brand").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def find_by_id(car_id):
        conn = BaseModel.get_connection()
        row = conn.execute("SELECT * FROM cars WHERE car_id=?", (car_id,)).fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    @staticmethod
    def update_availability(car_id, available):
        conn = BaseModel.get_connection()
        conn.execute("UPDATE cars SET is_available=? WHERE car_id=?", (available, car_id))
        conn.commit()
        conn.close()

    @staticmethod
    def count():
        conn = BaseModel.get_connection()
        count = conn.execute("SELECT COUNT(*) FROM cars").fetchone()[0]
        conn.close()
        return count

    @staticmethod
    def count_available():
        conn = BaseModel.get_connection()
        count = conn.execute("SELECT COUNT(*) FROM cars WHERE is_available=1").fetchone()[0]
        conn.close()
        return count


# ============================================================
# BOOKING MODEL
# ============================================================

class BookingModel(BaseModel):

    def __init__(self, user_id, car_id, start_date, end_date,
                 pickup_location, total_days, total_amount,
                 booking_id=None, status='pending', booked_at=None):
        self.booking_id = booking_id
        self.user_id = user_id
        self.car_id = car_id
        self.start_date = start_date
        self.end_date = end_date
        self.pickup_location = pickup_location
        self.total_days = total_days
        self.__total_amount = total_amount    # Encapsulated
        self.status = status
        self.booked_at = booked_at or datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def get_amount(self):
        return self.__total_amount

    @staticmethod
    def has_overlap(car_id, start_date, end_date, conn=None):
        """True if a confirmed/pending booking overlaps [start, end).
        Adjacent ranges (one ends the day the next starts) do not overlap."""
        own = conn is None
        conn = conn or BaseModel.get_connection()
        try:
            row = conn.execute(
                """SELECT 1 FROM bookings WHERE car_id=?
                   AND status IN ('confirmed','pending')
                   AND start_date < ? AND ? < end_date LIMIT 1""",
                (car_id, end_date, start_date)).fetchone()
            return row is not None
        finally:
            if own:
                conn.close()

    def save(self):
        conn = self.get_connection()
        try:
            # BEGIN IMMEDIATE takes the write lock before the overlap
            # check, so two concurrent requests cannot both pass it.
            conn.execute("BEGIN IMMEDIATE")
            if BookingModel.has_overlap(self.car_id, self.start_date,
                                        self.end_date, conn=conn):
                conn.rollback()
                return False
            conn.execute(
                """INSERT INTO bookings 
                (user_id, car_id, start_date, end_date, pickup_location, 
                 total_days, total_amount, status, booked_at) 
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (self.user_id, self.car_id, self.start_date, self.end_date,
                 self.pickup_location, self.total_days, self.__total_amount,
                 self.status, self.booked_at)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Error saving booking: {e}")
            return False
        finally:
            conn.close()

    def delete(self):
        if self.booking_id:
            conn = self.get_connection()
            conn.execute("DELETE FROM bookings WHERE booking_id=?", (self.booking_id,))
            conn.commit()
            conn.close()

    @staticmethod
    def get_user_bookings(user_id):
        conn = BaseModel.get_connection()
        rows = conn.execute(
            """SELECT b.*, c.brand, c.model, c.image_file, c.year
            FROM bookings b 
            JOIN cars c ON b.car_id = c.car_id 
            WHERE b.user_id=? 
            ORDER BY b.booked_at DESC""",
            (user_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_all_bookings():
        conn = BaseModel.get_connection()
        rows = conn.execute(
            """SELECT b.*, c.brand, c.model, u.username, u.email
            FROM bookings b 
            JOIN cars c ON b.car_id = c.car_id
            JOIN users u ON b.user_id = u.user_id
            ORDER BY b.booked_at DESC"""
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def update_status(booking_id, status):
        conn = BaseModel.get_connection()
        conn.execute("UPDATE bookings SET status=? WHERE booking_id=?", (status, booking_id))
        conn.commit()
        conn.close()

    @staticmethod
    def count():
        conn = BaseModel.get_connection()
        count = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
        conn.close()
        return count

    @staticmethod
    def total_revenue():
        conn = BaseModel.get_connection()
        rev = conn.execute(
            "SELECT SUM(total_amount) FROM bookings WHERE status='confirmed'"
        ).fetchone()[0]
        conn.close()
        return rev or 0


# ============================================================
# DATABASE SETUP
# ============================================================

def init_db():
    conn = sqlite3.connect(db_path(), timeout=10)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        is_admin INTEGER DEFAULT 0,
        phone TEXT,
        created_at TEXT NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS cars (
        car_id INTEGER PRIMARY KEY AUTOINCREMENT,
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        year INTEGER NOT NULL,
        car_type TEXT NOT NULL,
        price_per_day REAL NOT NULL,
        fuel_type TEXT NOT NULL,
        seats INTEGER NOT NULL,
        transmission TEXT NOT NULL,
        description TEXT,
        image_file TEXT,
        is_available INTEGER DEFAULT 1,
        added_at TEXT NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS bookings (
        booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        car_id INTEGER NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        pickup_location TEXT NOT NULL,
        total_days INTEGER NOT NULL,
        total_amount REAL NOT NULL,
        status TEXT DEFAULT 'pending',
        booked_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(user_id),
        FOREIGN KEY (car_id) REFERENCES cars(car_id)
    )''')

    conn.commit()

    # Seed sample cars if empty
    count = conn.execute("SELECT COUNT(*) FROM cars").fetchone()[0]
    if count == 0:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        sample_cars = [
            ("Toyota", "Corolla", 2023, "Sedan", 3500, "Petrol", 5,
             "Automatic", "Comfortable family sedan with modern features.", "car1.jpg", 1, now),
            ("Honda", "Civic", 2024, "Sedan", 4000, "Petrol", 5,
             "Automatic", "Sporty and fuel-efficient with turbo engine.", "car2.jpg", 1, now),
            ("Suzuki", "Vitara", 2023, "SUV", 5500, "Petrol", 5,
             "Automatic", "Compact SUV perfect for city and highway.", "car3.jpg", 1, now),
            ("Toyota", "Fortuner", 2024, "SUV", 9000, "Diesel", 7,
             "Automatic", "Powerful SUV with 7 seats, ideal for families.", "car4.jpg", 1, now),
            ("Tesla", "Model 3", 2024, "Sedan", 8500, "Electric", 5,
             "Automatic", "Premium electric car with 580km range.", "car5.jpg", 1, now),
            ("BMW", "3 Series", 2024, "Luxury", 15000, "Petrol", 5,
             "Automatic", "Luxury German performance sedan.", "car6.jpg", 1, now),
            ("Mercedes", "C-Class", 2024, "Luxury", 18000, "Petrol", 5,
             "Automatic", "Iconic luxury with superior comfort.", "car7.jpg", 1, now),
            ("Hyundai", "Tucson", 2023, "SUV", 6000, "Petrol", 5,
             "Automatic", "Modern crossover SUV with panoramic roof.", "car8.jpg", 1, now),
        ]
        conn.executemany(
            """INSERT INTO cars (brand, model, year, car_type, price_per_day, fuel_type,
            seats, transmission, description, image_file, is_available, added_at) 
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            sample_cars
        )
        conn.commit()

    conn.close()
    print("✅ Database initialized!")
