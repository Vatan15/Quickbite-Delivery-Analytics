"""
QuickBite Mock Data Generator
Produces 6 CSVs with baked-in correlations so EDA reveals root causes:
  - Dublin city-centre zones (D1, D2, D7) have worse delays
  - Friday/Saturday 18:00-20:30 peak hours have rider shortages
  - 23 specific restaurants have poor prep-time accuracy
  - Delay strongly drives rating (negative correlation)
  - Complaints cluster around low-rated orders
"""

import csv
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker('en_IE')  # Irish locale for realistic names/addresses
Faker.seed(42)
random.seed(42)

OUT = "/home/claude/quickbite_data"
import os
os.makedirs(OUT, exist_ok=True)

# -----------------------------
# 1. ZONES
# -----------------------------
zones_data = [
    # Dublin city centre - PROBLEM ZONES
    ("Z001", "Dublin 1", "Dublin", "City Centre", True),
    ("Z002", "Dublin 2", "Dublin", "City Centre", True),
    ("Z003", "Dublin 7", "Dublin", "City Centre", True),
    # Dublin suburbs - OK
    ("Z004", "Dublin 4", "Dublin", "Suburban", False),
    ("Z005", "Dublin 6", "Dublin", "Suburban", False),
    ("Z006", "Dublin 8", "Dublin", "Suburban", False),
    ("Z007", "Dublin 14", "Dublin", "Suburban", False),
    ("Z008", "Dublin 15", "Dublin", "Suburban", False),
    # Cork
    ("Z009", "Cork City", "Cork", "City Centre", False),
    ("Z010", "Cork Douglas", "Cork", "Suburban", False),
    # Galway
    ("Z011", "Galway City", "Galway", "City Centre", False),
    ("Z012", "Galway Salthill", "Galway", "Suburban", False),
]

with open(f"{OUT}/zones.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["zone_id", "zone_name", "city", "zone_type", "is_problem_zone"])
    for z in zones_data:
        w.writerow(z)

print(f"zones.csv: {len(zones_data)} rows")

# -----------------------------
# 2. CUSTOMERS (5,000)
# -----------------------------
NUM_CUSTOMERS = 5000
customers = []
with open(f"{OUT}/customers.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "customer_id", "first_name", "last_name", "email", "phone",
        "city", "zone_id", "signup_date", "is_quickbite_plus"
    ])
    for i in range(1, NUM_CUSTOMERS + 1):
        cid = f"C{i:05d}"
        fn = fake.first_name()
        ln = fake.last_name()
        email = f"{fn.lower()}.{ln.lower()}{i}@example.com"
        phone = f"+3538{random.randint(3,9)}{random.randint(1000000,9999999)}"
        # 70% Dublin, 20% Cork, 10% Galway
        r = random.random()
        if r < 0.7:
            city = "Dublin"
            zone = random.choice([z[0] for z in zones_data if z[2] == "Dublin"])
        elif r < 0.9:
            city = "Cork"
            zone = random.choice([z[0] for z in zones_data if z[2] == "Cork"])
        else:
            city = "Galway"
            zone = random.choice([z[0] for z in zones_data if z[2] == "Galway"])
        signup = fake.date_between(start_date="-3y", end_date="-30d").isoformat()
        plus = random.random() < 0.15
        row = [cid, fn, ln, email, phone, city, zone, signup, plus]
        w.writerow(row)
        customers.append({"id": cid, "zone": zone, "city": city})

print(f"customers.csv: {NUM_CUSTOMERS} rows")

# -----------------------------
# 3. RESTAURANTS (450) - 23 are problem restaurants
# -----------------------------
CUISINES = ["Italian", "Chinese", "Indian", "Mexican", "American",
            "Japanese", "Thai", "Irish", "Vegetarian", "Mediterranean"]
NUM_RESTAURANTS = 450
PROBLEM_RESTAURANT_COUNT = 23
restaurants = []

with open(f"{OUT}/restaurants.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "restaurant_id", "restaurant_name", "cuisine", "zone_id",
        "city", "join_date", "is_problem_restaurant", "avg_prep_time_promised_mins"
    ])
    for i in range(1, NUM_RESTAURANTS + 1):
        rid = f"R{i:04d}"
        name = f"{fake.company()} {random.choice(['Kitchen','Grill','Bistro','Diner','House','Eatery'])}"
        cuisine = random.choice(CUISINES)
        # 60% Dublin, 25% Cork, 15% Galway
        r = random.random()
        if r < 0.6:
            zone = random.choice([z[0] for z in zones_data if z[2] == "Dublin"])
            city = "Dublin"
        elif r < 0.85:
            zone = random.choice([z[0] for z in zones_data if z[2] == "Cork"])
            city = "Cork"
        else:
            zone = random.choice([z[0] for z in zones_data if z[2] == "Galway"])
            city = "Galway"
        join_date = fake.date_between(start_date="-4y", end_date="-60d").isoformat()
        is_problem = i <= PROBLEM_RESTAURANT_COUNT  # First 23 are problem restaurants
        promised_prep = random.randint(12, 25)
        row = [rid, name, cuisine, zone, city, join_date, is_problem, promised_prep]
        w.writerow(row)
        restaurants.append({
            "id": rid, "zone": zone, "city": city,
            "is_problem": is_problem, "promised_prep": promised_prep
        })

print(f"restaurants.csv: {NUM_RESTAURANTS} rows (23 problem restaurants)")

# -----------------------------
# 4. RIDERS (600)
# -----------------------------
NUM_RIDERS = 600
riders = []
with open(f"{OUT}/riders.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "rider_id", "first_name", "last_name", "phone",
        "vehicle_type", "home_zone_id", "city", "join_date", "is_active"
    ])
    for i in range(1, NUM_RIDERS + 1):
        rid = f"RD{i:04d}"
        fn = fake.first_name()
        ln = fake.last_name()
        phone = f"+3538{random.randint(3,9)}{random.randint(1000000,9999999)}"
        vehicle = random.choices(
            ["Bicycle", "E-Bike", "Scooter", "Car"],
            weights=[35, 30, 25, 10]
        )[0]
        r = random.random()
        if r < 0.6:
            zone = random.choice([z[0] for z in zones_data if z[2] == "Dublin"])
            city = "Dublin"
        elif r < 0.85:
            zone = random.choice([z[0] for z in zones_data if z[2] == "Cork"])
            city = "Cork"
        else:
            zone = random.choice([z[0] for z in zones_data if z[2] == "Galway"])
            city = "Galway"
        join_date = fake.date_between(start_date="-3y", end_date="-15d").isoformat()
        is_active = random.random() < 0.92
        row = [rid, fn, ln, phone, vehicle, zone, city, join_date, is_active]
        w.writerow(row)
        riders.append({"id": rid, "zone": zone, "city": city})

print(f"riders.csv: {NUM_RIDERS} rows")

# -----------------------------
# 5. ORDERS (50,000) - the big one, with correlations
# -----------------------------
NUM_ORDERS = 50000
START = datetime(2025, 4, 1)
END = datetime(2026, 3, 31)
DAYS = (END - START).days

# Helper: is this a peak-hour shortage window?
def is_peak_shortage(dt):
    # Friday (4) and Saturday (5), 18:00-20:30
    return dt.weekday() in (4, 5) and (dt.hour == 18 or dt.hour == 19 or (dt.hour == 20 and dt.minute <= 30))

# Helper: calculate realistic delay based on zone, time, restaurant
def calc_delay(zone_id, order_dt, restaurant):
    base_delay = random.gauss(0, 3)  # baseline noise +/- a few mins
    # Problem zones add delay
    if zone_id in ("Z001", "Z002", "Z003"):
        base_delay += random.gauss(8, 4)
    # Peak shortage windows add severe delay
    if is_peak_shortage(order_dt):
        base_delay += random.gauss(12, 5)
    # Problem restaurants add delay (prep-time inaccuracy)
    if restaurant["is_problem"]:
        base_delay += random.gauss(10, 4)
    return max(-5, int(base_delay))  # delay can be slightly negative (early)

# Helper: rating as a function of delay (strong negative correlation)
def calc_rating(delay_mins):
    if delay_mins <= 0:
        base = 5.0
    elif delay_mins <= 5:
        base = 4.7
    elif delay_mins <= 10:
        base = 4.2
    elif delay_mins <= 15:
        base = 3.5
    elif delay_mins <= 25:
        base = 2.8
    else:
        base = 2.0
    # Add noise, clip to [1, 5], round to nearest 0.5
    noisy = base + random.gauss(0, 0.4)
    noisy = max(1.0, min(5.0, noisy))
    return round(noisy * 2) / 2

orders = []
with open(f"{OUT}/orders.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "order_id", "customer_id", "restaurant_id", "rider_id", "zone_id",
        "order_datetime", "promised_delivery_mins", "actual_delivery_mins",
        "delay_mins", "on_time_flag", "order_value_eur", "rating",
        "rating_band", "is_cancelled", "cancellation_reason"
    ])
    for i in range(1, NUM_ORDERS + 1):
        oid = f"O{i:07d}"
        customer = random.choice(customers)
        # 80% order from restaurants in their own city
        if random.random() < 0.8:
            city_rests = [r for r in restaurants if r["city"] == customer["city"]]
            restaurant = random.choice(city_rests) if city_rests else random.choice(restaurants)
        else:
            restaurant = random.choice(restaurants)
        # rider from same city
        city_riders = [r for r in riders if r["city"] == customer["city"]]
        rider = random.choice(city_riders) if city_riders else random.choice(riders)
        zone_id = customer["zone"]

        # Datetime skewed toward evenings and weekends
        day_offset = random.randint(0, DAYS - 1)
        hour_weights = [1,1,1,1,1,1,1,2,3,3,2,4,8,6,3,3,4,6,12,14,10,6,3,2]
        hour = random.choices(range(24), weights=hour_weights)[0]
        minute = random.randint(0, 59)
        order_dt = START + timedelta(days=day_offset, hours=hour, minutes=minute)

        promised = restaurant["promised_prep"] + random.randint(15, 25)  # prep + delivery
        delay = calc_delay(zone_id, order_dt, restaurant)
        actual = promised + delay
        on_time = delay <= 5

        # 6% cancellation rate, higher in problem zones/peak
        cancel_prob = 0.04
        if zone_id in ("Z001", "Z002", "Z003"):
            cancel_prob += 0.03
        if is_peak_shortage(order_dt):
            cancel_prob += 0.05
        is_cancelled = random.random() < cancel_prob
        cancellation_reason = ""
        if is_cancelled:
            cancellation_reason = random.choices(
                ["No rider available", "Restaurant closed", "Customer cancelled", "Address issue"],
                weights=[50, 15, 25, 10]
            )[0]
            rating = ""
            rating_band = ""
        else:
            rating = calc_rating(delay)
            if rating >= 4.5:
                rating_band = "Excellent"
            elif rating >= 3.5:
                rating_band = "Good"
            elif rating >= 2.5:
                rating_band = "Average"
            else:
                rating_band = "Poor"

        order_value = round(random.uniform(12, 75), 2)

        row = [
            oid, customer["id"], restaurant["id"], rider["id"], zone_id,
            order_dt.strftime("%Y-%m-%d %H:%M:%S"),
            promised, actual if not is_cancelled else "",
            delay if not is_cancelled else "",
            on_time if not is_cancelled else "",
            order_value, rating, rating_band,
            is_cancelled, cancellation_reason
        ]
        w.writerow(row)
        if not is_cancelled and rating != "":
            orders.append({
                "id": oid, "customer_id": customer["id"],
                "restaurant_id": restaurant["id"], "rider_id": rider["id"],
                "rating": rating, "order_dt": order_dt, "delay": delay
            })

print(f"orders.csv: {NUM_ORDERS} rows ({len(orders)} non-cancelled)")

# -----------------------------
# 6. COMPLAINTS (~4,200) - concentrated on low-rated orders
# -----------------------------
# About 15% of low-rated orders generate a complaint
complaints_list = []
for o in orders:
    # complaint probability depends on rating
    if o["rating"] <= 2.0:
        p = 0.75
    elif o["rating"] <= 3.0:
        p = 0.35
    elif o["rating"] <= 3.5:
        p = 0.10
    else:
        p = 0.01
    if random.random() < p:
        complaints_list.append(o)

CATEGORIES = ["Cold Food", "Late Delivery", "Missing Items", "Rider Issue", "Wrong Order", "Other"]
RESOLUTION_CODES = ["Refund Full", "Refund Partial", "Voucher Issued", "Apology Only", "No Action"]

with open(f"{OUT}/complaints.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "case_id", "order_id", "customer_id", "category", "severity",
        "opened_at", "resolved_at", "resolution_mins", "resolution_code",
        "refund_amount_eur", "agent_id", "sla_breached"
    ])
    for i, o in enumerate(complaints_list, 1):
        case_id = f"CASE{i:05d}"
        # Category weighted by delay (late/cold more likely when delay is high)
        if o["delay"] > 15:
            category = random.choices(
                CATEGORIES, weights=[30, 40, 10, 10, 5, 5]
            )[0]
        else:
            category = random.choices(
                CATEGORIES, weights=[15, 15, 25, 15, 15, 15]
            )[0]

        if o["rating"] <= 2.0:
            severity = "High"
        elif o["rating"] <= 3.0:
            severity = "Medium"
        else:
            severity = "Low"

        opened = o["order_dt"] + timedelta(minutes=random.randint(30, 180))
        # Pre-intervention: poor resolution times (mean ~48h, high variance)
        resolution_mins = max(30, int(random.gauss(2880, 1200)))
        resolved = opened + timedelta(minutes=resolution_mins)
        sla_breached = resolution_mins > 1440  # 24h SLA

        resolution_code = random.choice(RESOLUTION_CODES)
        if resolution_code in ("Refund Full", "Refund Partial"):
            refund = round(random.uniform(5, 40), 2)
        elif resolution_code == "Voucher Issued":
            refund = round(random.uniform(5, 15), 2)
        else:
            refund = 0

        agent_id = f"AGT{random.randint(1, 25):03d}"

        w.writerow([
            case_id, o["id"], o["customer_id"], category, severity,
            opened.strftime("%Y-%m-%d %H:%M:%S"),
            resolved.strftime("%Y-%m-%d %H:%M:%S"),
            resolution_mins, resolution_code, refund, agent_id, sla_breached
        ])

print(f"complaints.csv: {len(complaints_list)} rows")

print("\nAll files written to:", OUT)
print("Files:")
for fn in sorted(os.listdir(OUT)):
    size_kb = os.path.getsize(f"{OUT}/{fn}") / 1024
    print(f"  {fn}  ({size_kb:.0f} KB)")
