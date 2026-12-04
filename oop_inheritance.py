# ============================================================
#        OOP - INHERITANCE EXAMPLES
#        Car Rental Management System
#        Student: LuxeDrive
# ============================================================
# Inheritance: Child class parent class ki properties aur methods use karta hai
# Syntax: class ChildClass(ParentClass):


# ============================================================
# BASE / PARENT CLASS
# ============================================================

class Car:
    """Base Car class - Parent"""

    def __init__(self, brand, model, year, price_per_day):
        self.brand = brand
        self.model = model
        self.year = year
        self.price_per_day = price_per_day
        self.is_available = True

    def get_info(self):
        return f"{self.year} {self.brand} {self.model}"

    def get_price(self):
        return f"PKR {self.price_per_day}/day"

    def book(self):
        if self.is_available:
            self.is_available = False
            return f"{self.get_info()} booked successfully!"
        return "Car is not available!"

    def return_car(self):
        self.is_available = True
        return f"{self.get_info()} returned!"

    def __str__(self):
        status = "Available" if self.is_available else "Booked"
        return f"{self.get_info()} | {self.get_price()} | {status}"


# ============================================================
# CHILD CLASSES - SINGLE INHERITANCE
# ============================================================

class ElectricCar(Car):
    """Electric Car - inherits from Car"""

    def __init__(self, brand, model, year, price_per_day, battery_range, charging_time):
        super().__init__(brand, model, year, price_per_day)  # Parent init
        self.battery_range = battery_range      # Extra attribute
        self.charging_time = charging_time      # Extra attribute
        self.car_type = "Electric"

    def get_info(self):
        # Method override - parent method ko replace karo
        return f"⚡ {super().get_info()} (Electric)"

    def charge_status(self):
        return f"Range: {self.battery_range}km | Charge Time: {self.charging_time}hrs"


class PetrolCar(Car):
    """Petrol Car - inherits from Car"""

    def __init__(self, brand, model, year, price_per_day, fuel_tank, mileage):
        super().__init__(brand, model, year, price_per_day)
        self.fuel_tank = fuel_tank      # Liters
        self.mileage = mileage          # km per liter
        self.car_type = "Petrol"

    def get_info(self):
        return f"⛽ {super().get_info()} (Petrol)"

    def get_range(self):
        total_range = self.fuel_tank * self.mileage
        return f"Full tank range: {total_range}km"


class DieselCar(Car):
    """Diesel Car - inherits from Car"""

    def __init__(self, brand, model, year, price_per_day, fuel_tank, mileage):
        super().__init__(brand, model, year, price_per_day)
        self.fuel_tank = fuel_tank
        self.mileage = mileage
        self.car_type = "Diesel"

    def get_info(self):
        return f"🔧 {super().get_info()} (Diesel)"

    def get_range(self):
        total_range = self.fuel_tank * self.mileage
        return f"Full tank range: {total_range}km"


class HybridCar(Car):
    """Hybrid Car - inherits from Car"""

    def __init__(self, brand, model, year, price_per_day, battery_range, fuel_tank):
        super().__init__(brand, model, year, price_per_day)
        self.battery_range = battery_range
        self.fuel_tank = fuel_tank
        self.car_type = "Hybrid"

    def get_info(self):
        return f"🔋 {super().get_info()} (Hybrid)"

    def total_range(self):
        fuel_range = self.fuel_tank * 15  # avg mileage
        total = self.battery_range + fuel_range
        return f"Total Range: {total}km (Electric: {self.battery_range}km + Fuel: {fuel_range}km)"


# ============================================================
# MULTILEVEL INHERITANCE
# ============================================================

class LuxuryElectricCar(ElectricCar):
    """Luxury Electric Car - inherits from ElectricCar which inherits from Car
       Car → ElectricCar → LuxuryElectricCar
    """

    def __init__(self, brand, model, year, price_per_day, battery_range, charging_time, features):
        super().__init__(brand, model, year, price_per_day, battery_range, charging_time)
        self.features = features        # List of luxury features
        self.car_type = "Luxury Electric"

    def get_info(self):
        return f"👑 {self.year} {self.brand} {self.model} (Luxury Electric)"

    def show_features(self):
        return "Features: " + " | ".join(self.features)


# ============================================================
# DEMO / TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 55)
    print("       INHERITANCE DEMO - CAR RENTAL SYSTEM")
    print("=" * 55)

    # Create objects
    car1 = ElectricCar("Tesla", "Model 3", 2024, 8000, 580, 8)
    car2 = PetrolCar("Toyota", "Corolla", 2023, 3500, 50, 14)
    car3 = DieselCar("Honda", "BRV", 2023, 4500, 45, 16)
    car4 = HybridCar("Toyota", "Prius", 2024, 5500, 80, 40)
    car5 = LuxuryElectricCar(
        "BMW", "iX", 2024, 15000, 630, 6,
        ["Sunroof", "Heated Seats", "Auto Pilot", "Massage Seats"]
    )

    all_cars = [car1, car2, car3, car4, car5]

    print("\n📋 ALL CARS:")
    for car in all_cars:
        print(f"  {car}")

    print("\n🔍 EXTRA INFO:")
    print(f"  {car1.charge_status()}")
    print(f"  {car2.get_range()}")
    print(f"  {car4.total_range()}")
    print(f"  {car5.show_features()}")

    print("\n📝 BOOKING TEST:")
    print(f"  {car1.book()}")
    print(f"  {car1.book()}")    # Try to book again
    print(f"  {car1.return_car()}")

    print("\n✅ Parent class check:")
    print(f"  Is Tesla a Car? {isinstance(car1, Car)}")
    print(f"  Is Tesla an ElectricCar? {isinstance(car1, ElectricCar)}")
    print(f"  Is BMW a Car? {isinstance(car5, Car)}")
    print(f"  Is BMW an ElectricCar? {isinstance(car5, ElectricCar)}")
    print(f"  Is BMW a LuxuryElectricCar? {isinstance(car5, LuxuryElectricCar)}")
