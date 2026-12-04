# ============================================================
#        OOP - ENCAPSULATION EXAMPLES
#        Car Rental Management System
#        Student: LuxeDrive
# ============================================================
# Encapsulation: Data ko protect karna
# Private: __ (double underscore) - sirf class ke andar accessible
# Protected: _ (single underscore) - warning: bahar use nahi karna chahiye
# Public: normal - sab access kar sakte hain


# ============================================================
# USER CLASS - Encapsulation Example
# ============================================================

class User:
    """User class with encapsulated sensitive data"""

    def __init__(self, user_id, username, email, password):
        # Public attributes - koi bhi access kar sakta hai
        self.user_id = user_id
        self.username = username
        self.email = email

        # Private attributes - class ke bahar directly accessible nahi
        self.__password = password          # __ = private
        self.__wallet_balance = 0.0         # __ = private
        self.__total_bookings = 0           # __ = private
        self.__is_admin = False             # __ = private

    # ---- GETTERS ----

    def get_balance(self):
        """Wallet balance dekhne ke liye"""
        return self.__wallet_balance

    def get_booking_count(self):
        """Total bookings dekhne ke liye"""
        return self.__total_bookings

    def is_admin(self):
        """Admin status check"""
        return self.__is_admin

    # ---- SETTERS ----

    def set_admin(self, status: bool):
        """Admin status set karna (sirf authorized code se)"""
        if isinstance(status, bool):
            self.__is_admin = status

    def add_balance(self, amount):
        """Wallet mein paise add karna"""
        if amount > 0:
            self.__wallet_balance += amount
            return f"✅ PKR {amount:,.0f} added. Balance: PKR {self.__wallet_balance:,.0f}"
        return "❌ Amount must be positive!"

    def deduct_balance(self, amount):
        """Booking ke waqt balance kaat'na"""
        if amount <= 0:
            return "❌ Invalid amount!"
        if self.__wallet_balance < amount:
            return f"❌ Insufficient balance! Need PKR {amount:,.0f}, have PKR {self.__wallet_balance:,.0f}"
        self.__wallet_balance -= amount
        return f"✅ PKR {amount:,.0f} deducted. Remaining: PKR {self.__wallet_balance:,.0f}"

    def increment_bookings(self):
        """Booking complete hone pe count badhao"""
        self.__total_bookings += 1

    # ---- PASSWORD METHODS ----

    def verify_password(self, pwd):
        """Login ke waqt password verify karna"""
        return self.__password == pwd

    def change_password(self, old_pwd, new_pwd):
        """Password change karna"""
        if not self.verify_password(old_pwd):
            return "❌ Wrong current password!"
        if len(new_pwd) < 6:
            return "❌ New password must be at least 6 characters!"
        self.__password = new_pwd
        return "✅ Password changed successfully!"

    def __str__(self):
        role = "Admin" if self.__is_admin else "User"
        return f"[{role}] {self.username} ({self.email}) | Balance: PKR {self.__wallet_balance:,.0f} | Bookings: {self.__total_bookings}"


# ============================================================
# CAR CLASS - Encapsulation Example
# ============================================================

class Car:
    """Car class with encapsulated rental data"""

    def __init__(self, car_id, brand, model, price_per_day):
        # Public
        self.car_id = car_id
        self.brand = brand
        self.model = model

        # Private - sensitive/controlled data
        self.__price_per_day = price_per_day
        self.__total_revenue = 0.0
        self.__booking_count = 0
        self.__is_available = True
        self.__current_renter = None

    # Getters
    def get_price(self):
        return self.__price_per_day

    def get_revenue(self):
        return self.__total_revenue

    def get_booking_count(self):
        return self.__booking_count

    def is_available(self):
        return self.__is_available

    def get_current_renter(self):
        return self.__current_renter

    # Setter with validation
    def set_price(self, new_price):
        if new_price < 500:
            return "❌ Price too low! Minimum PKR 500/day"
        if new_price > 100000:
            return "❌ Price too high! Maximum PKR 100,000/day"
        self.__price_per_day = new_price
        return f"✅ Price updated to PKR {new_price:,.0f}/day"

    def book_car(self, renter_name, days):
        if not self.__is_available:
            return f"❌ Car already rented to {self.__current_renter}!"
        cost = self.__price_per_day * days
        self.__is_available = False
        self.__current_renter = renter_name
        self.__total_revenue += cost
        self.__booking_count += 1
        return f"✅ Booked for {renter_name} | {days} days | Cost: PKR {cost:,.0f}"

    def return_car(self):
        if self.__is_available:
            return "❌ Car is not currently rented!"
        renter = self.__current_renter
        self.__is_available = True
        self.__current_renter = None
        return f"✅ Car returned by {renter}"

    def __str__(self):
        status = "🟢 Available" if self.__is_available else f"🔴 Rented ({self.__current_renter})"
        return f"{self.brand} {self.model} | PKR {self.__price_per_day:,.0f}/day | {status}"


# ============================================================
# BOOKING CLASS - Encapsulation Example
# ============================================================

class Booking:
    """Booking class with protected calculation logic"""

    BOOKING_COUNTER = 0  # Class variable

    def __init__(self, user_id, car_id, days):
        Booking.BOOKING_COUNTER += 1

        # Public
        self.booking_id = f"BK{Booking.BOOKING_COUNTER:04d}"
        self.user_id = user_id
        self.car_id = car_id
        self.days = days
        self.status = "Pending"

        # Private - internal calculations
        self.__base_rate = 0
        self.__discount = 0
        self.__tax = 0
        self.__final_amount = 0

    def set_base_rate(self, rate):
        self.__base_rate = rate
        self.__calculate_totals()

    def __calculate_totals(self):
        """Private method - bahar call nahi kar sakte"""
        subtotal = self.__base_rate * self.days

        # Discount logic
        if self.days >= 7:
            self.__discount = subtotal * 0.15   # 15% for week+
        elif self.days >= 3:
            self.__discount = subtotal * 0.05   # 5% for 3+ days
        else:
            self.__discount = 0

        discounted = subtotal - self.__discount
        self.__tax = discounted * 0.05          # 5% tax
        self.__final_amount = discounted + self.__tax

    def get_breakdown(self):
        """Cost breakdown dikhana"""
        subtotal = self.__base_rate * self.days
        return {
            "booking_id": self.booking_id,
            "days": self.days,
            "base_rate": f"PKR {self.__base_rate:,.0f}/day",
            "subtotal": f"PKR {subtotal:,.0f}",
            "discount": f"PKR {self.__discount:,.0f}",
            "tax_5%": f"PKR {self.__tax:,.0f}",
            "TOTAL": f"PKR {self.__final_amount:,.0f}"
        }

    def get_final_amount(self):
        return self.__final_amount

    def confirm(self):
        self.status = "Confirmed"
        return f"✅ {self.booking_id} Confirmed! Pay: PKR {self.__final_amount:,.0f}"

    def cancel(self):
        self.status = "Cancelled"
        return f"❌ {self.booking_id} Cancelled!"


# ============================================================
# DEMO / TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 55)
    print("      ENCAPSULATION DEMO - CAR RENTAL SYSTEM")
    print("=" * 55)

    # USER DEMO
    print("\n👤 USER ENCAPSULATION:")
    user = User(1, "demo_user", "demo@example.com", "mypass123")
    print(f"  Username: {user.username}")            # Public ✅
    # print(user.__password)                         # ERROR - Private ❌

    print(f"  Balance: PKR {user.get_balance():,.0f}")
    print(f"  {user.add_balance(10000)}")
    print(f"  {user.add_balance(5000)}")
    print(f"  {user.verify_password('wrongpass')}")
    print(f"  {user.verify_password('mypass123')}")
    print(f"  {user.change_password('mypass123', 'newpass456')}")
    print(f"  Admin? {user.is_admin()}")

    # CAR DEMO
    print("\n🚗 CAR ENCAPSULATION:")
    car = Car(1, "Toyota", "Corolla", 3500)
    print(f"  {car}")
    # print(car.__price_per_day)   # ERROR - Private ❌
    print(f"  Price: PKR {car.get_price():,.0f}/day")
    print(f"  {car.set_price(200)}")       # Too low
    print(f"  {car.set_price(4000)}")      # Valid
    print(f"  {car.book_car('Guest', 5)}")
    print(f"  {car.book_car('Someone', 2)}")   # Already booked
    print(f"  Revenue: PKR {car.get_revenue():,.0f}")
    print(f"  {car.return_car()}")

    # BOOKING DEMO
    print("\n📋 BOOKING ENCAPSULATION:")
    booking = Booking(user_id=1, car_id=1, days=7)
    booking.set_base_rate(4000)
    breakdown = booking.get_breakdown()
    for key, val in breakdown.items():
        print(f"  {key}: {val}")
    print(f"  {booking.confirm()}")
