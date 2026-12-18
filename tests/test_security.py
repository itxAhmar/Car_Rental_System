import os, re, sys, threading
from datetime import date, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("SECRET_KEY", "test-secret")
_tmp = os.path.join(os.path.dirname(__file__), "_tmp_test.db")
if os.path.exists(_tmp):
    os.remove(_tmp)
os.environ["DATABASE_PATH"] = _tmp
import app as app_module
from models import BookingModel, CarModel, init_db
from werkzeug.security import generate_password_hash
from models import UserModel

init_db()
D = date.today() + timedelta(days=10)


def csrf(client):
    html = client.get("/login").get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def make_user(client, email):
    t = csrf(client)
    client.post("/register", data={"csrf_token": t, "username": "T", "email": email,
                                   "password": "password123", "phone": ""})
    t = csrf(client)
    client.post("/login", data={"csrf_token": t, "email": email, "password": "password123"})


def book(client, car_id, start, end):
    html = client.get(f"/booking/{car_id}").get_data(as_text=True)
    t = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    return client.post(f"/booking/{car_id}", data={
        "csrf_token": t, "start_date": start.isoformat(),
        "end_date": end.isoformat(), "pickup_location": "Lahore"})


def test_no_hardcoded_secret_or_default_admin():
    src = open(os.path.join(os.path.dirname(__file__), "..", "app.py")).read()
    assert "car_rental_secret_key_2024" not in src and "admin123" not in src
    assert app_module.app.secret_key == "test-secret"  # from env


def test_csrf_and_post_only_logout():
    c = app_module.app.test_client()
    assert c.post("/login", data={"email": "x@y.z", "password": "p"}).status_code == 400
    make_user(c, "csrf@example.com")
    assert c.get("/logout").status_code == 405
    html = c.get("/dashboard").get_data(as_text=True)
    t = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    assert c.post("/logout", data={"csrf_token": t}).status_code == 302


def test_date_range_availability_overlap_and_adjacent():
    car_id = CarModel.get_all()[0]["car_id"]
    a = app_module.app.test_client(); make_user(a, "a@example.com")
    b = app_module.app.test_client(); make_user(b, "b@example.com")
    assert book(a, car_id, D, D + timedelta(days=3)).status_code == 302
    # overlapping range for another user is refused (stays on booking page)
    r = book(b, car_id, D + timedelta(days=1), D + timedelta(days=4))
    assert b"already booked" in r.data
    # non-overlapping + adjacent ranges are fine: car is NOT globally blocked
    assert book(b, car_id, D + timedelta(days=3), D + timedelta(days=5)).status_code == 302
    assert book(b, car_id, D + timedelta(days=20), D + timedelta(days=22)).status_code == 302


def test_cancel_frees_only_its_range():
    car_id = CarModel.get_all()[1]["car_id"]
    a = app_module.app.test_client(); make_user(a, "c@example.com")
    book(a, car_id, D, D + timedelta(days=2))
    uid = UserModel.find_by_email("c@example.com")["user_id"]
    bid = BookingModel.get_user_bookings(uid)[0]["booking_id"]
    assert a.get(f"/cancel_booking/{bid}").status_code == 405  # POST only
    html = a.get("/dashboard").get_data(as_text=True)
    t = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    a.post(f"/cancel_booking/{bid}", data={"csrf_token": t})
    assert not BookingModel.has_overlap(car_id, D.isoformat(), (D + timedelta(days=2)).isoformat())


def test_concurrent_booking_only_one_wins():
    car_id = CarModel.get_all()[2]["car_id"]
    uid = UserModel.find_by_email("a@example.com")["user_id"]
    start, end = (D + timedelta(days=40)).isoformat(), (D + timedelta(days=42)).isoformat()
    results = []
    def attempt():
        results.append(BookingModel(user_id=uid, car_id=car_id, start_date=start,
                                    end_date=end, pickup_location="Lahore",
                                    total_days=2, total_amount=100, status="confirmed").save())
    threads = [threading.Thread(target=attempt) for _ in range(6)]
    [t.start() for t in threads]; [t.join() for t in threads]
    assert results.count(True) == 1
