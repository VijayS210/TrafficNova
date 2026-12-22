<div align="center">

# 🚦 TrafficNova

### AI-Based Road & Parking Congestion Prediction Platform

Smart multi-city route planning, date-aware holiday traffic forecasting, real-time parking occupancy insights, and live OSRM bypass routing across **India's 12 busiest metropolitan cities**.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://trafficnova.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![XGBoost](https://img.shields.io/badge/XGBoost-ML_Engine-189AB4?style=for-the-badge)](https://xgboost.readthedocs.io/)
[![Leaflet](https://img.shields.io/badge/Leaflet-Interactive_Maps-199900?style=for-the-badge&logo=leaflet&logoColor=white)](https://leafletjs.com/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

</div>

---

## Overview

**TrafficNova** is a full-stack smart mobility web application that predicts road congestion levels and parking lot occupancy across **12 major Indian metropolitan cities**:

> **Bengaluru** • **Hyderabad** • **Mumbai** • **Chennai** • **Delhi** • **Kolkata** • **Pune** • **Ahmedabad** • **Surat** • **Jaipur** • **Lucknow** • **Kochi**

It combines **machine learning forecasts** with **live interactive mapping** (`Leaflet` + `OSRM` routing) and **state-specific Indian holiday detection** to help commuters compare primary corridors against alternative bypass routes, prioritize intermediate stops, and inspect 24-hour congestion trends.

---

## Key Features

- **12-City Metro Network:** Switch seamlessly between 12 Indian metros—each with 15 tracked hubs, city-wide traffic overlays, and dynamic map centering.
- **Holiday-Aware AI Forecasting:** Uses Python's `holidays` library with state codes (`KA`, `TG`, `MH`, `TN`, `DL`, `WB`, `GJ`, `RJ`, `UP`, `KL`) so public holidays (even on Mondays) automatically shift from weekday office-rush predictions to holiday/weekend traffic patterns.
- **Interactive Map & Bypass Routing:** Color-coded traffic corridors, clickable parking hubs (`P`), and side-by-side comparison of primary vs. alternative bypass routes (`ETA`, distance, and congestion delay).
- **Performance Caching:** Built-in `functools.lru_cache` caching for single-call OSRM route lookups, state holiday calendars, and Nominatim geocoding for fast repeat queries.
- **Multi-Stop Priority Planning:** Add intermediate stops between origin and destination and automatically route through them in order.
- **Live Traffic Simulation:** Real-time telemetry panel simulating active corridor vehicles, road density, and average flow speed with Start / Pause / Reset controls.
- **Dual Luxury Themes:** Toggle cleanly between **Dark Mode (Midnight Teal)** and **Light Mode (Warm Ivory & Champagne Gold)** synced across both the dashboard and history pages.
- **Filterable Search History & Replay:** SQLite-backed route history filterable by time window, traffic severity, and metro city—click any past search to reload it directly onto the map.
- **Self-Healing Database Schema:** Automatic `PRAGMA table_info` schema validation on startup prevents SQLite column mismatch errors across deployments.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, Flask, Gunicorn, SQLite (`traffic_app.db`) |
| **Machine Learning** | XGBoost, Scikit-learn, Pandas, NumPy, Joblib |
| **Calendar Logic** | Python `holidays` (National & State-specific Indian holidays) |
| **Frontend** | HTML5, CSS3 (Dark & Warm Ivory themes), Vanilla JavaScript |
| **Maps & Routing** | Leaflet.js, OSRM Routing API, OpenStreetMap Nominatim |
| **Deployment** | Render (Auto-deploy from GitHub `main`) |

---

## Supported Metropolitan Cities

| City | State Code | Sample Tracked Hubs |
| :--- | :---: | :--- |
| Bengaluru | `KA` | Silk Board, Whitefield, Electronic City, MG Road |
| Hyderabad | `TG` | HITEC City, Gachibowli, Madhapur, Banjara Hills |
| Mumbai | `MH` | Andheri, Bandra Kurla Complex, Dadar, Lower Parel |
| Chennai | `TN` | T. Nagar, Guindy, Velachery, OMR Sholinganallur |
| Delhi | `DL` | Connaught Place, Saket, Dwarka, Nehru Place |
| Kolkata | `WB` | Park Street, Salt Lake Sector V, Howrah, New Town |
| Pune | `MH` | Hinjewadi IT Park, Shivajinagar, Kharadi, Viman Nagar |
| Ahmedabad | `GJ` | SG Highway, Prahlad Nagar, Navrangpura, GIFT City |
| Surat | `GJ` | Adajan, Vesu, Varachha, Athwa Gate |
| Jaipur | `RJ` | Malviya Nagar, Vaishali Nagar, MI Road, Tonk Road |
| Lucknow | `UP` | Gomti Nagar, Hazratganj, Charbagh, Indira Nagar |
| Kochi | `KL` | Infopark Kakkanad, Edappally, MG Road, Vyttila Hub |

---

## Project Structure

```text
TrafficNova/
├── data/                        # Generated 12-city traffic & parking datasets
├── models/                      # Trained ML models (.pkl)
├── static/
│   └── style.css                # Responsive styles, animations & dual theme tokens
├── templates/
│   ├── index.html               # Main route planner, map & simulation dashboard
│   ├── history.html             # Filterable 12-city search history page
│   └── login.html               # Split-screen authentication & city selector
├── backend.py                   # Flask server, cached OSRM/holiday logic & APIs
├── generate_multicity_data.py   # 12-metro synthetic dataset generator
├── train_models.py              # Script to train road & parking ML models
├── requirements.txt             # Production dependencies for Render
└── README.md