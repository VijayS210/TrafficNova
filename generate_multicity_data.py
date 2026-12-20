import os
import random
from datetime import datetime, timedelta
import pandas as pd

os.makedirs("data", exist_ok=True)

CITIES = {
    "Bengaluru": [
        "Silk Board Junction", "Marathahalli", "Whitefield", "Electronic City",
        "Koramangala", "Indiranagar", "MG Road", "Majestic", "Hebbal",
        "Yeshwantpur", "Jayanagar", "BTM Layout", "HSR Layout", "KR Puram", "Yelahanka"
    ],
    "Hyderabad": [
        "HITEC City", "Gachibowli", "Madhapur", "Banjara Hills",
        "Jubilee Hills", "Secunderabad", "Begumpet", "Kukatpally",
        "Ameerpet", "Dilsukhnagar", "Charminar", "Miyapur", "LB Nagar", "Kondapur", "Uppal"
    ],
    "Mumbai": [
        "Andheri", "Bandra Kurla Complex", "Dadar", "Lower Parel",
        "Colaba", "Borivali", "Powai", "Thane West", "Worli",
        "Malad", "Kurla", "Chembur", "Ghatkopar", "Goregaon", "Marine Drive"
    ],
    "Chennai": [
        "T. Nagar", "Guindy", "Velachery", "OMR Sholinganallur",
        "Anna Nagar", "Adyar", "Tambaram", "Nungambakkam", "Egmore",
        "Porur", "Chromepet", "Thiruvanmiyur", "Vadapalani", "Koyambedu", "Mylapore"
    ],
    "Delhi": [
        "Connaught Place", "Saket", "Dwarka", "Rohini",
        "Karol Bagh", "Lajpat Nagar", "Chandni Chowk", "Nehru Place",
        "Rajouri Garden", "Vasant Kunj", "Hauz Khas", "Pitampura",
        "Janakpuri", "Mayur Vihar", "South Extension"
    ],
    "Kolkata": [
        "Park Street", "Salt Lake Sector V", "Howrah Station", "Esplanade",
        "Gariahat", "New Town", "Ballygunge", "Shyambazar", "Jadavpur",
        "Behala", "Dum Dum", "Tollygunge", "Sealdah", "Alipore", "Rashbehari"
    ],
    "Pune": [
        "Hinjewadi IT Park", "Shivajinagar", "Kharadi", "Kothrud",
        "Viman Nagar", "Hadapsar", "Swargate", "Wakad", "Baner",
        "Aundh", "Koregaon Park", "Pimpri-Chinchwad", "Magarpatta", "Deccan", "Katraj"
    ],
    "Ahmedabad": [
        "SG Highway", "Prahlad Nagar", "Navrangpura", "Bopal",
        "Maninagar", "Kalupur Station", "Satellite", "GIFT City",
        "Vastrapur", "Chandkheda", "Naranpura", "Ashram Road", "Thaltej", "Gota", "Iscon"
    ],
    "Surat": [
        "Adajan", "Vesu", "Varachha", "Katargam", "Athwa Gate",
        "Surat Railway Station", "Piplod", "Udhna", "Citylight",
        "Dumas Road", "Althan", "Majura Gate", "Pal", "Rander", "Sarthana"
    ],
    "Jaipur": [
        "Malviya Nagar", "Vaishali Nagar", "Mansarovar", "MI Road",
        "Ajmer Road", "Jagatpura", "Sindhi Camp", "Tonk Road",
        "C-Scheme", "Raja Park", "Bapu Nagar", "Sodala", "Jhotwara", "Bani Park", "Sitapura"
    ],
    "Lucknow": [
        "Gomti Nagar", "Hazratganj", "Charbagh Station", "Alambagh",
        "Indira Nagar", "Shaheed Path", "Aminabad", "Mahanagar",
        "Aliganj", "Vikas Nagar", "Chowk", "Jankipuram", "Rajajipuram", "Sushant Golf City", "Kaiserbagh"
    ],
    "Kochi": [
        "Infopark Kakkanad", "Edappally", "MG Road", "Vyttila Mobility Hub",
        "Aluva", "Fort Kochi", "Kalamassery", "Palarivattom",
        "Kadavanthra", "Kaloor", "Tripunithura", "Marine Drive Kochi", "Panampilly Nagar", "Vennala", "Ernakulam South"
    ],
}

def generate_dataset(days=14):
    rows = []
    start_date = datetime.now() - timedelta(days=days)

    for city, locations in CITIES.items():
        for loc in locations:
            base_popularity = random.uniform(0.85, 1.25)
            for d in range(days):
                current_dt = start_date + timedelta(days=d)
                day_of_week = current_dt.weekday()
                is_weekend = 1 if day_of_week >= 5 else 0
                date_str = current_dt.strftime("%Y-%m-%d")

                for hour in range(24):
                    weather = random.choices([0, 1, 2], weights=[0.55, 0.30, 0.15])[0]

                    # Peak-hour congestion pattern
                    if not is_weekend and (8 <= hour <= 11 or 17 <= hour <= 21):
                        cong_score = 72 + random.uniform(-10, 22)
                    elif is_weekend and (12 <= hour <= 21):
                        cong_score = 62 + random.uniform(-12, 20)
                    elif 0 <= hour <= 5:
                        cong_score = 18 + random.uniform(-8, 12)
                    else:
                        cong_score = 45 + random.uniform(-10, 15)

                    cong_score = cong_score * base_popularity + (weather * 8)
                    cong_score = max(5, min(100, cong_score))

                    if cong_score >= 68:
                        road_level = 2  # HIGH
                    elif cong_score >= 40:
                        road_level = 1  # MODERATE
                    else:
                        road_level = 0  # LOW

                    parking_occ = max(8, min(98, round(cong_score * random.uniform(0.82, 1.08))))

                    rows.append({
                        "city": city,
                        "location": loc,
                        "date": date_str,
                        "hour": hour,
                        "day_of_week": day_of_week,
                        "is_weekend": is_weekend,
                        "weather": weather,
                        "congestion_score": round(cong_score, 1),
                        "road_level": road_level,
                        "parking_occ": parking_occ,
                    })

    df = pd.DataFrame(rows)
    out_path = os.path.join("data", "multicity_road_parking.csv")
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} rows across {len(CITIES)} cities -> {out_path}")

if __name__ == "__main__":
    generate_dataset()