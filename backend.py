import os
import math
import sqlite3
import random
from datetime import datetime
from functools import lru_cache
import requests
import joblib
import holidays
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "trafficnova-secret-key-2026")

DB_PATH = "traffic_app.db"

# =========================================================
# 12 INDIAN METROPOLITAN CITIES, STATE CODES & COORDINATES
# =========================================================
CITY_DATA = {
    "Bengaluru": {
        "center": [12.9716, 77.5946],
        "state": "KA",
        "locations": {
            "Silk Board Junction": (12.9177, 77.6238),
            "Marathahalli": (12.9591, 77.6974),
            "Whitefield": (12.9698, 77.7500),
            "Electronic City": (12.8452, 77.6602),
            "Koramangala": (12.9352, 77.6245),
            "Indiranagar": (12.9784, 77.6408),
            "MG Road": (12.9756, 77.6066),
            "Majestic": (12.9767, 77.5713),
            "Hebbal": (13.0358, 77.5970),
            "Yeshwantpur": (13.0250, 77.5499),
            "Jayanagar": (12.9308, 77.5838),
            "BTM Layout": (12.9166, 77.6101),
            "HSR Layout": (12.9121, 77.6446),
            "KR Puram": (13.0012, 77.6961),
            "Yelahanka": (13.1007, 77.5963),
        },
    },
    "Hyderabad": {
        "center": [17.3850, 78.4867],
        "state": "TG",
        "locations": {
            "HITEC City": (17.4435, 78.3772),
            "Gachibowli": (17.4401, 78.3489),
            "Madhapur": (17.4486, 78.3908),
            "Banjara Hills": (17.4156, 78.4347),
            "Jubilee Hills": (17.4326, 78.4071),
            "Secunderabad": (17.4399, 78.4983),
            "Begumpet": (17.4447, 78.4664),
            "Kukatpally": (17.4948, 78.3996),
            "Ameerpet": (17.4375, 78.4483),
            "Dilsukhnagar": (17.3688, 78.5247),
            "Charminar": (17.3616, 78.4747),
            "Miyapur": (17.4968, 78.3614),
            "LB Nagar": (17.3457, 78.5522),
            "Kondapur": (17.4622, 78.3568),
            "Uppal": (17.4058, 78.5591),
        },
    },
    "Mumbai": {
        "center": [19.0760, 72.8777],
        "state": "MH",
        "locations": {
            "Andheri": (19.1136, 72.8697),
            "Bandra Kurla Complex": (19.0653, 72.8687),
            "Dadar": (19.0178, 72.8478),
            "Lower Parel": (18.9977, 72.8376),
            "Colaba": (18.9067, 72.8147),
            "Borivali": (19.2307, 72.8567),
            "Powai": (19.1176, 72.9060),
            "Thane West": (19.2183, 72.9781),
            "Worli": (19.0176, 72.8162),
            "Malad": (19.1874, 72.8484),
            "Kurla": (19.0726, 72.8845),
            "Chembur": (19.0522, 72.9005),
            "Ghatkopar": (19.0860, 72.9090),
            "Goregaon": (19.1663, 72.8526),
            "Marine Drive": (18.9432, 72.8235),
        },
    },
    "Chennai": {
        "center": [13.0827, 80.2707],
        "state": "TN",
        "locations": {
            "T. Nagar": (13.0418, 80.2341),
            "Guindy": (13.0067, 80.2206),
            "Velachery": (12.9815, 80.2180),
            "OMR Sholinganallur": (12.9010, 80.2279),
            "Anna Nagar": (13.0850, 80.2101),
            "Adyar": (13.0012, 80.2565),
            "Tambaram": (12.9249, 80.1000),
            "Nungambakkam": (13.0569, 80.2425),
            "Egmore": (13.0732, 80.2609),
            "Porur": (13.0382, 80.1565),
            "Chromepet": (12.9516, 80.1462),
            "Thiruvanmiyur": (12.9830, 80.2594),
            "Vadapalani": (13.0500, 80.2121),
            "Koyambedu": (13.0694, 80.1948),
            "Mylapore": (13.0368, 80.2676),
        },
    },
    "Delhi": {
        "center": [28.6139, 77.2090],
        "state": "DL",
        "locations": {
            "Connaught Place": (28.6315, 77.2167),
            "Saket": (28.5245, 77.2066),
            "Dwarka": (28.5921, 77.0460),
            "Rohini": (28.7495, 77.0565),
            "Karol Bagh": (28.6514, 77.1907),
            "Lajpat Nagar": (28.5677, 77.2433),
            "Chandni Chowk": (28.6506, 77.2303),
            "Nehru Place": (28.5494, 77.2519),
            "Rajouri Garden": (28.6415, 77.1209),
            "Vasant Kunj": (28.5200, 77.1590),
            "Hauz Khas": (28.5494, 77.2001),
            "Pitampura": (28.7033, 77.1323),
            "Janakpuri": (28.6219, 77.0878),
            "Mayur Vihar": (28.6095, 77.2950),
            "South Extension": (28.5721, 77.2219),
        },
    },
    "Kolkata": {
        "center": [22.5726, 88.3639],
        "state": "WB",
        "locations": {
            "Park Street": (22.5513, 88.3532),
            "Salt Lake Sector V": (22.5735, 88.4331),
            "Howrah Station": (22.5839, 88.3426),
            "Esplanade": (22.5646, 88.3514),
            "Gariahat": (22.5186, 88.3652),
            "New Town": (22.5867, 88.4774),
            "Ballygunge": (22.5280, 88.3659),
            "Shyambazar": (22.6015, 88.3735),
            "Jadavpur": (22.4955, 88.3709),
            "Behala": (22.4981, 88.3109),
            "Dum Dum": (22.6225, 88.4200),
            "Tollygunge": (22.4989, 88.3455),
            "Sealdah": (22.5645, 88.3700),
            "Alipore": (22.5313, 88.3324),
            "Rashbehari": (22.5176, 88.3463),
        },
    },
    "Pune": {
        "center": [18.5204, 73.8567],
        "state": "MH",
        "locations": {
            "Hinjewadi IT Park": (18.5913, 73.7389),
            "Shivajinagar": (18.5308, 73.8475),
            "Kharadi": (18.5515, 73.9497),
            "Kothrud": (18.5074, 73.8077),
            "Viman Nagar": (18.5679, 73.9143),
            "Hadapsar": (18.5089, 73.9259),
            "Swargate": (18.5018, 73.8636),
            "Wakad": (18.5987, 73.7688),
            "Baner": (18.5590, 73.7868),
            "Aundh": (18.5580, 73.8075),
            "Koregaon Park": (18.5362, 73.8940),
            "Pimpri-Chinchwad": (18.6298, 73.7997),
            "Magarpatta": (18.5158, 73.9272),
            "Deccan": (18.5167, 73.8415),
            "Katraj": (18.4575, 73.8677),
        },
    },
    "Ahmedabad": {
        "center": [23.0225, 72.5714],
        "state": "GJ",
        "locations": {
            "SG Highway": (23.0300, 72.5078),
            "Prahlad Nagar": (23.0121, 72.5076),
            "Navrangpura": (23.0365, 72.5611),
            "Bopal": (23.0338, 72.4633),
            "Maninagar": (22.9962, 72.6033),
            "Kalupur Station": (23.0268, 72.6009),
            "Satellite": (23.0260, 72.5236),
            "GIFT City": (23.1591, 72.6844),
            "Vastrapur": (23.0350, 72.5293),
            "Chandkheda": (23.1066, 72.5877),
            "Naranpura": (23.0592, 72.5562),
            "Ashram Road": (23.0338, 72.5698),
            "Thaltej": (23.0497, 72.5174),
            "Gota": (23.0977, 72.5491),
            "Iscon": (23.0279, 72.5072),
        },
    },
    "Surat": {
        "center": [21.1702, 72.8311],
        "state": "GJ",
        "locations": {
            "Adajan": (21.1959, 72.7933),
            "Vesu": (21.1418, 72.7709),
            "Varachha": (21.2130, 72.8617),
            "Katargam": (21.2298, 72.8347),
            "Athwa Gate": (21.1844, 72.8091),
            "Surat Railway Station": (21.2049, 72.8411),
            "Piplod": (21.1604, 72.7798),
            "Udhna": (21.1725, 72.8520),
            "Citylight": (21.1656, 72.7964),
            "Dumas Road": (21.1246, 72.7351),
            "Althan": (21.1502, 72.8037),
            "Majura Gate": (21.1835, 72.8203),
            "Pal": (21.1869, 72.7746),
            "Rander": (21.2185, 72.7972),
            "Sarthana": (21.2300, 72.8980),
        },
    },
    "Jaipur": {
        "center": [26.9124, 75.7873],
        "state": "RJ",
        "locations": {
            "Malviya Nagar": (26.8549, 75.8243),
            "Vaishali Nagar": (26.9116, 75.7438),
            "Mansarovar": (26.8505, 75.7628),
            "MI Road": (26.9163, 75.8142),
            "Ajmer Road": (26.8919, 75.7460),
            "Jagatpura": (26.8289, 75.8620),
            "Sindhi Camp": (26.9225, 75.7988),
            "Tonk Road": (26.8660, 75.8022),
            "C-Scheme": (26.9056, 75.7969),
            "Raja Park": (26.8973, 75.8281),
            "Bapu Nagar": (26.8780, 75.8039),
            "Sodala": (26.9036, 75.7748),
            "Jhotwara": (26.9462, 75.7483),
            "Bani Park": (26.9275, 75.7897),
            "Sitapura": (26.7842, 75.8286),
        },
    },
    "Lucknow": {
        "center": [26.8467, 80.9462],
        "state": "UP",
        "locations": {
            "Gomti Nagar": (26.8496, 81.0072),
            "Hazratganj": (26.8489, 80.9462),
            "Charbagh Station": (26.8318, 80.9191),
            "Alambagh": (26.8127, 80.9036),
            "Indira Nagar": (26.8856, 80.9963),
            "Shaheed Path": (26.8035, 80.9904),
            "Aminabad": (26.8470, 80.9277),
            "Mahanagar": (26.8756, 80.9532),
            "Aliganj": (26.8982, 80.9410),
            "Vikas Nagar": (26.8947, 80.9616),
            "Chowk": (26.8685, 80.9062),
            "Jankipuram": (26.9234, 80.9442),
            "Rajajipuram": (26.8474, 80.8810),
            "Sushant Golf City": (26.7810, 81.0019),
            "Kaiserbagh": (26.8543, 80.9333),
        },
    },
    "Kochi": {
        "center": [9.9312, 76.2673],
        "state": "KL",
        "locations": {
            "Infopark Kakkanad": (10.0104, 76.3614),
            "Edappally": (10.0261, 76.3125),
            "MG Road": (9.9700, 76.2830),
            "Vyttila Mobility Hub": (9.9675, 76.3204),
            "Aluva": (10.1076, 76.3516),
            "Fort Kochi": (9.9658, 76.2421),
            "Kalamassery": (10.0558, 76.3219),
            "Palarivattom": (10.0056, 76.3065),
            "Kadavanthra": (9.9665, 76.2983),
            "Kaloor": (9.9922, 76.2925),
            "Tripunithura": (9.9487, 76.3464),
            "Marine Drive Kochi": (9.9816, 76.2756),
            "Panampilly Nagar": (9.9587, 76.2961),
            "Vennala": (9.9949, 76.3204),
            "Ernakulam South": (9.9685, 76.2908),
        },
    },
}

CITIES_LIST = list(CITY_DATA.keys())

# =========================================================
# CACHED HOLIDAY DETECTION USING PYTHON `holidays` LIBRARY
# =========================================================
@lru_cache(maxsize=32)
def get_holiday_calendar(state_code, year):
    try:
        return holidays.India(subdiv=state_code, years=year)
    except Exception:
        return holidays.India(years=year)

def check_indian_holiday(dt, city):
    state_code = CITY_DATA.get(city, {}).get("state", "KA")
    in_holidays = get_holiday_calendar(state_code, dt.year)
    target_date = dt.date()
    if target_date in in_holidays:
        return True, str(in_holidays.get(target_date))
    return False, ""

# =========================================================
# OPTIONAL MODEL LOADING (Falls back to smart simulation)
# =========================================================
road_model = None
parking_model = None
DEMO_MODE = True

try:
    road_path = os.path.join("models", "road_model.pkl")
    park_path = os.path.join("models", "parking_model.pkl")
    if os.path.exists(road_path) and os.path.exists(park_path):
        road_model = joblib.load(road_path)
        parking_model = joblib.load(park_path)
        DEMO_MODE = False
except Exception:
    DEMO_MODE = True

# =========================================================
# DATABASE SETUP (with auto-fix for old users table)
# =========================================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Auto-fix old users table
    cur.execute("PRAGMA table_info(users)")
    u_cols = [row[1] for row in cur.fetchall()]
    if u_cols and ("name" not in u_cols or "password_hash" not in u_cols):
        cur.execute("DROP TABLE users")

    # Auto-fix old search_history table
    cur.execute("PRAGMA table_info(search_history)")
    h_cols = [row[1] for row in cur.fetchall()]
    required_h = {"user_email", "city_name", "iso_timestamp", "searched_at"}
    if h_cols and not required_h.issubset(set(h_cols)):
        cur.execute("DROP TABLE search_history")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            city_name TEXT DEFAULT 'Bengaluru',
            origin_name TEXT,
            dest_name TEXT,
            travel_date TEXT,
            travel_hour INTEGER,
            weather_label TEXT,
            traffic_status TEXT,
            parking_occ INTEGER,
            primary_eta INTEGER,
            searched_at TEXT,
            iso_timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# =========================================================
# HELPERS: CACHED GEOCODING, ROUTING & PREDICTION
# =========================================================
def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

@lru_cache(maxsize=128)
def geocode_nominatim(query, city):
    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": f"{query}, {city}, India", "format": "json", "limit": 1},
            headers={"User-Agent": "TrafficNovaApp/1.0"},
            timeout=3,
        )
        if resp.status_code == 200 and resp.json():
            hit = resp.json()[0]
            return float(hit["lat"]), float(hit["lon"])
    except Exception:
        pass
    return None

def resolve_coords(city, loc_name, custom_text=""):
    city_info = CITY_DATA.get(city, CITY_DATA["Bengaluru"])
    if loc_name != "CUSTOM" and loc_name in city_info["locations"]:
        lat, lon = city_info["locations"][loc_name]
        return {"name": loc_name, "lat": lat, "lon": lon}

    query = custom_text.strip() or loc_name
    hit = geocode_nominatim(query, city)
    if hit:
        return {"name": query, "lat": hit[0], "lon": hit[1]}

    clat, clon = city_info["center"]
    return {
        "name": query,
        "lat": clat + random.uniform(-0.02, 0.02),
        "lon": clon + random.uniform(-0.02, 0.02),
    }

def interpolate_coords(p1, p2, steps=12):
    return [
        [p1[0] + (p2[0] - p1[0]) * i / steps, p1[1] + (p2[1] - p1[1]) * i / steps]
        for i in range(steps + 1)
    ]

@lru_cache(maxsize=256)
def fetch_osrm_routes_cached(coord_str):
    url = f"https://router.project-osrm.org/route/v1/driving/{coord_str}"
    try:
        resp = requests.get(
            url,
            params={"overview": "full", "geometries": "geojson", "alternatives": "true"},
            timeout=3,
        )
        if resp.status_code == 200:
            routes = resp.json().get("routes", [])
            parsed = []
            for r in routes[:2]:
                parsed.append({
                    "coords": [[c[1], c[0]] for c in r["geometry"]["coordinates"]],
                    "distance_km": round(r["distance"] / 1000.0, 2),
                    "duration_min": max(4, round(r["duration"] / 60.0)),
                })
            if parsed:
                return tuple(parsed)
    except Exception:
        pass
    return ()

def get_routes(points, need_alt=False):
    coord_str = ";".join([f"{round(lon, 4)},{round(lat, 4)}" for lat, lon in points])
    cached = fetch_osrm_routes_cached(coord_str)
    if cached:
        primary = cached[0]
        alt = cached[1] if (need_alt and len(cached) > 1) else None
        return primary, alt

    coords = []
    total_dist = 0.0
    for i in range(len(points) - 1):
        seg = interpolate_coords(points[i], points[i + 1], steps=8)
        coords.extend(seg[:-1] if i < len(points) - 2 else seg)
        total_dist += haversine_km(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1])
    total_dist = round(total_dist * 1.15, 2)
    dur_min = max(6, round(total_dist * 3.1))
    primary = {"coords": coords, "distance_km": total_dist, "duration_min": dur_min}
    return primary, None

def predict_congestion(hour, weather, is_non_working_day):
    if not is_non_working_day and (8 <= hour <= 11 or 17 <= hour <= 21):
        base = 76
    elif is_non_working_day and (12 <= hour <= 21):
        base = 52
    elif 0 <= hour <= 5:
        base = 20
    else:
        base = 44

    score = min(98, max(10, base + weather * 9 + random.randint(-5, 6)))
    if score >= 68:
        road_level = 2
        est_delay = random.randint(12, 26)
    elif score >= 40:
        road_level = 1
        est_delay = random.randint(5, 11)
    else:
        road_level = 0
        est_delay = random.randint(0, 4)

    parking_occ = min(98, max(12, round(score * random.uniform(0.85, 1.05))))
    return road_level, parking_occ, est_delay, score

# =========================================================
# AUTH & PAGE ROUTES
# =========================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        action = request.form.get("action", "login")
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        name = request.form.get("name", "").strip()

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        if action == "register":
            if not name or not email or not password:
                error = "Please fill in all fields."
            else:
                try:
                    cur.execute(
                        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                        (name, email, generate_password_hash(password)),
                    )
                    conn.commit()
                    session["user_name"] = name
                    session["user_email"] = email
                    session.setdefault("active_city", "Bengaluru")
                    conn.close()
                    return redirect(url_for("index"))
                except sqlite3.IntegrityError:
                    error = "An account with this email already exists."
        else:
            cur.execute("SELECT name, password_hash FROM users WHERE email = ?", (email,))
            row = cur.fetchone()
            if row and check_password_hash(row[1], password):
                session["user_name"] = row[0]
                session["user_email"] = email
                session.setdefault("active_city", "Bengaluru")
                conn.close()
                return redirect(url_for("index"))
            error = "Invalid email or password."

        conn.close()

    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/set-city/<city>")
def set_city(city):
    if city in CITY_DATA:
        session["active_city"] = city
    return redirect(url_for("index"))

@app.route("/")
def index():
    if "user_email" not in session:
        return redirect(url_for("login"))
    active_city = session.get("active_city", "Bengaluru")
    if active_city not in CITY_DATA:
        active_city = "Bengaluru"
    locs = list(CITY_DATA[active_city]["locations"].keys())
    return render_template(
        "index.html",
        user_name=session["user_name"],
        user_email=session["user_email"],
        active_city=active_city,
        cities=CITIES_LIST,
        city_center=CITY_DATA[active_city]["center"],
        origins=locs,
        destinations=locs,
        demo_mode=DEMO_MODE,
    )

@app.route("/history")
def history_page():
    if "user_email" not in session:
        return redirect(url_for("login"))
    active_city = session.get("active_city", "Bengaluru")
    return render_template(
        "history.html",
        user_name=session["user_name"],
        user_email=session["user_email"],
        active_city=active_city,
        cities=CITIES_LIST,
    )

# =========================================================
# API ENDPOINTS
# =========================================================
@app.route("/api/predict", methods=["POST"])
def api_predict():
    body = request.get_json() or {}
    city = body.get("city", session.get("active_city", "Bengaluru"))
    if city not in CITY_DATA:
        city = "Bengaluru"

    orig_info = resolve_coords(city, body.get("origin", ""), body.get("custom_origin", ""))
    dest_info = resolve_coords(city, body.get("destination", ""), body.get("custom_dest", ""))

    raw_stops = body.get("stops", []) or []
    stops = []
    for idx, st in enumerate(raw_stops, start=1):
        st_info = resolve_coords(city, st.get("location", ""), st.get("custom_name", ""))
        st_info["priority"] = idx
        stops.append(st_info)

    date_str = body.get("date") or datetime.now().strftime("%Y-%m-%d")
    hour = int(body.get("hour", 19))
    weather = int(body.get("weather", 1))
    weather_labels = {0: "Clear Sky", 1: "Cloudy / Humid", 2: "Heavy Rain"}

    is_holiday = False
    holiday_name = ""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        is_holiday, holiday_name = check_indian_holiday(dt, city)
        is_non_working_day = 1 if (dt.weekday() >= 5 or is_holiday) else 0
    except Exception:
        is_non_working_day = 0

    road_level, parking_occ, est_delay, _ = predict_congestion(hour, weather, is_non_working_day)
    available_pct = max(2, 100 - parking_occ)

    waypoints = [(orig_info["lat"], orig_info["lon"])]
    waypoints.extend([(s["lat"], s["lon"]) for s in stops])
    waypoints.append((dest_info["lat"], dest_info["lon"]))

    primary_route, alt_route = get_routes(waypoints, need_alt=(road_level >= 1))

    city_locs = list(CITY_DATA[city]["locations"].items())
    city_network = []
    for i in range(min(5, len(city_locs) - 1)):
        n1, c1 = city_locs[i]
        n2, c2 = city_locs[(i + 3) % len(city_locs)]
        seg_lvl = max(0, min(2, road_level + random.choice([-1, 0, 0])))
        city_network.append({
            "name": f"{n1} – {n2}",
            "coords": interpolate_coords(c1, c2, steps=6),
            "road_level": seg_lvl,
        })

    hourly_road = []
    hourly_parking = []
    for h in range(24):
        _, p_h, _, s_h = predict_congestion(h, weather, is_non_working_day)
        hourly_road.append(s_h)
        hourly_parking.append(p_h)

    traffic_status = ["LOW", "MODERATE", "HIGH"][road_level]
    primary_eta = primary_route["duration_min"] + est_delay

    if body.get("save_history", True) and "user_email" in session:
        dest_label = dest_info["name"]
        if stops:
            dest_label += f" (+{len(stops)} stops)"
        now = datetime.now()
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            """
            INSERT INTO search_history
            (user_email, city_name, origin_name, dest_name, travel_date, travel_hour,
             weather_label, traffic_status, parking_occ, primary_eta, searched_at, iso_timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_email"], city, orig_info["name"], dest_label,
                date_str, hour, weather_labels.get(weather, "Cloudy"),
                traffic_status, parking_occ, primary_eta,
                now.strftime("%d %b, %I:%M %p"), now.isoformat(),
            ),
        )
        conn.commit()
        conn.close()

    return jsonify({
        "city": city,
        "origin": orig_info,
        "destination": dest_info,
        "stops": stops,
        "road_level": road_level,
        "parking_occ": parking_occ,
        "available_pct": available_pct,
        "est_delay": est_delay,
        "is_holiday": is_holiday,
        "holiday_name": holiday_name,
        "primary_route": primary_route,
        "alt_route": alt_route,
        "city_network": city_network,
        "hourly_road": hourly_road,
        "hourly_parking": hourly_parking,
    })

@app.route("/api/history")
def api_history():
    if "user_email" not in session:
        return jsonify([])
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM search_history WHERE user_email = ? ORDER BY id DESC LIMIT 100",
        (session["user_email"],),
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/history/clear", methods=["POST"])
def api_history_clear():
    if "user_email" not in session:
        return jsonify({"ok": False})
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM search_history WHERE user_email = ?", (session["user_email"],))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=True)