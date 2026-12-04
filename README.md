# LuxeDrive — Premium Car Rental System (3D Premium Edition)

A complete Flask car rental web app with a cinematic, premium 3D front-end:
full-screen hero with parallax, scroll-driven storytelling, 3D-tilt car cards,
glassmorphism UI and real photos of every car in the fleet.

## Fleet (all photos are the real make & model)

| # | Car | Price/day |
|---|-----|-----------|
| 1 | Toyota Corolla 2023 (Sedan) | PKR 3,500 |
| 2 | Honda Civic 2024 (Sedan) | PKR 4,000 |
| 3 | Suzuki Vitara 2023 (SUV) | PKR 5,500 |
| 4 | Toyota Fortuner 2024 (SUV) | PKR 9,000 |
| 5 | Tesla Model 3 2024 (Sedan, Electric) | PKR 8,500 |
| 6 | BMW 3 Series 2024 (Luxury) | PKR 15,000 |
| 7 | Mercedes C-Class 2024 (Luxury) | PKR 18,000 |
| 8 | Hyundai Tucson 2023 (SUV) | PKR 6,000 |

Car photos live in `static/cars/` (`car1.jpg` … `car8.jpg`, plus `hero.jpg`
and `auth.jpg`). All images are freely licensed (Wikimedia Commons) — see
`static/cars/CREDITS.md` for the source and licence of every photo.

## How to run

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

The SQLite database (`database.db`) is created automatically on first run,
seeded with the 8 cars above and the admin account.

## Demo logins

| Role  | Email                | Password |
|-------|----------------------|----------|
| Admin | admin@carrental.com  | admin123 |
| User  | Register a new account from the website | — |

## What you can do

- **Browse cars** — filter by Sedan / SUV / Luxury / Electric.
- **Book a car** — pick dates and a pickup city; the price is calculated
  live (5% discount for 3+ days, 15% for 7+ days, 5% tax).
- **Dashboard** — see your bookings, cancel a confirmed booking.
- **Admin panel** — stats, all bookings, add / enable / disable / delete
  cars, manage users and roles.

## Project structure

```
app.py                  Flask app — routes, auth, booking logic
models.py               SQLite models (User, Car, Booking) with OOP
oop_concepts.py         OOP concept demos (abstraction, polymorphism…)
oop_inheritance.py      Inheritance demo
oop_encapsulation.py    Encapsulation demo
requirements.txt        Flask + Werkzeug
templates/              Jinja templates (premium 3D theme)
static/css/style.css    Complete premium theme
static/js/script.js     Scroll reveals, hero parallax, 3D card tilt
static/cars/            Real car photos (see CREDITS.md)
```

## Notes

- Internet is needed on first load for the Google Fonts (Space Grotesk +
  Inter); the site falls back to system fonts offline.
- The app runs on Flask's development server — for production use a
  production WSGI server and change the secret key in `app.py`.
