# ============================================================
#        OOP CONCEPTS - TEACHER DEMO FILE
#        Car Rental Management System
#        Student: LuxeDrive
# ============================================================


# ============================================================
# 1. INHERITANCE
# ============================================================
# Inheritance means: Ek class dusri class ki properties le leti hai
# Parent class → Child class

class Vehicle:
    def __init__(self, brand, model, year):
        self.brand = brand
        self.model = model
        self.year = year

    def get_info(self):
        return f"{self.year} {self.brand} {self.model}"

    def start_engine(self):
        return "Engine started!"


class Car(Vehicle):
    def __init__(self, brand, model, year, num_doors):
        super().__init__(brand, model, year)  # Parent class ko call karo
        self.num_doors = num_doors

    def get_info(self):
        return f"{super().get_info()} - {self.num_doors} doors"


class ElectricCar(Car):
    def __init__(self, brand, model, year, num_doors, battery_range):
        super().__init__(brand, model, year, num_doors)
        self.battery_range = battery_range

    def start_engine(self):
        return "Silent electric motor started!"

    def get_battery_info(self):
        return f"Battery Range: {self.battery_range} km"


class PetrolCar(Car):
    def __init__(self, brand, model, year, num_doors, fuel_tank):
        super().__init__(brand, model, year, num_doors)
        self.fuel_tank = fuel_tank

    def refuel(self):
        return f"Fuel tank ({self.fuel_tank}L) refueled!"


# Demo
car1 = ElectricCar("Tesla", "Model S", 2024, 4, 600)
car2 = PetrolCar("Toyota", "Corolla", 2023, 4, 50)
print(car1.get_info())
print(car1.start_engine())
print(car1.get_battery_info())
print(car2.refuel())


# ============================================================
# 2. ENCAPSULATION
# ============================================================
# Encapsulation means: Data ko private rakhna aur getters/setters se access karna
# __ double underscore → private variable

class User:
    def __init__(self, username, password):
        self.username = username
        self.__password = password      # Private → direct access nahi
        self.__balance = 0.0            # Private → sirf methods se access

    # Getter - password check karne ke liye
    def check_password(self, pwd):
        return self.__password == pwd

    # Setter - password change karne ke liye
    def set_password(self, old_pwd, new_pwd):
        if self.check_password(old_pwd):
            self.__password = new_pwd
            return "Password changed successfully!"
        return "Wrong old password!"

    # Getter - balance dekhne ke liye
    def get_balance(self):
        return self.__balance

    # Setter - balance add karne ke liye
    def add_balance(self, amount):
        if amount > 0:
            self.__balance += amount
            return f"PKR {amount} added. New balance: PKR {self.__balance}"
        return "Invalid amount!"


# Demo
user = User("demo_user", "mypassword123")
print(user.username)                          # Accessible
# print(user.__password)                      # ERROR! Private
print(user.check_password("mypassword123"))   # True
print(user.get_balance())                     # 0.0
print(user.add_balance(5000))


# ============================================================
# 3. POLYMORPHISM
# ============================================================
# Polymorphism means: Ek hi method ka alag alag classes mein alag behavior
# "Many forms" - same method, different results

class Booking:
    def calculate_cost(self, days):
        return days * 1000  # Base rate

class StandardBooking(Booking):
    def calculate_cost(self, days):
        rate = 3000  # PKR per day
        return days * rate

class LuxuryBooking(Booking):
    def calculate_cost(self, days):
        rate = 8000  # PKR per day
        discount = 0.10 if days > 5 else 0  # 10% discount for 5+ days
        total = days * rate
        return total - (total * discount)

class ElectricBooking(Booking):
    def calculate_cost(self, days):
        rate = 5000  # PKR per day
        charging_fee = 200  # flat fee
        return (days * rate) + charging_fee


# Polymorphism in action - same method, different results
bookings = [StandardBooking(), LuxuryBooking(), ElectricBooking()]
for booking in bookings:
    cost = booking.calculate_cost(3)  # Same method call
    print(f"{booking.__class__.__name__}: PKR {cost}")


# ============================================================
# 4. ABSTRACTION
# ============================================================
# Abstraction means: Complex details chupaana, sirf important cheezein dikhana
# ABC = Abstract Base Class → blueprint banana

from abc import ABC, abstractmethod

class AbstractCar(ABC):

    @abstractmethod
    def get_fuel_type(self):
        """Har car ko ye method implement karna hoga"""
        pass

    @abstractmethod
    def calculate_rental_rate(self):
        """Har car ki apni rental rate hogi"""
        pass

    def display_info(self):
        # Ye method sab cars ke liye same rahega
        print(f"Fuel: {self.get_fuel_type()} | Rate: PKR {self.calculate_rental_rate()}/day")


class SedanCar(AbstractCar):
    def get_fuel_type(self):
        return "Petrol"

    def calculate_rental_rate(self):
        return 3500


class SUVCar(AbstractCar):
    def get_fuel_type(self):
        return "Diesel"

    def calculate_rental_rate(self):
        return 6000


class HybridCar(AbstractCar):
    def get_fuel_type(self):
        return "Petrol + Electric"

    def calculate_rental_rate(self):
        return 5000


# Demo
cars = [SedanCar(), SUVCar(), HybridCar()]
for car in cars:
    car.display_info()


# ============================================================
# END OF OOP CONCEPTS
# ============================================================
