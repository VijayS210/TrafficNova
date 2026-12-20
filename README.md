<div align="center">

# TrafficNova
### AI-Based Road & Parking Congestion Prediction Platform

*Smart multi-city route planning, real-time traffic simulation, parking occupancy forecasting, and alternative bypass recommendations powered by XGBoost and OSRM.*

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-ML%20Model-10B981?style=for-the-badge)
![Leaflet](https://img.shields.io/badge/Leaflet-Interactive%20Maps-199900?style=for-the-badge&logo=leaflet&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

</div>

---

## Overview

**TrafficNova** is a full-stack smart mobility web application that predicts road congestion levels and parking lot occupancy across **6 major Indian metro cities**: **Bengaluru, Hyderabad, Mumbai, Chennai, Delhi, and Kolkata**.

It combines machine learning forecasts (`XGBoost`) with live interactive mapping (`Leaflet` + `OSRM` routing) to help commuters compare primary corridors against alternative bypass routes, prioritize intermediate stops, and inspect 24-hour congestion trends.

---

## Key Features

- **AI Congestion & Parking Forecasting:** Uses trained `XGBoost` models to predict traffic severity (`LOW`, `MODERATE`, `HIGH`), congestion delay, and parking availability with an explainable factor breakdown (vehicle density, historical traffic, time of day, and weather).
- **Multi-City Corridor Network:** Switch instantly between Bengaluru, Hyderabad, Mumbai, Chennai, Delhi, and Kolkata—each with its own local hubs, bypass routes, and city-wide traffic overlay.
- **Interactive Map & Route Comparison:** Segmented color-coded traffic corridors, clickable parking hubs (`P`), checkpoints, and side-by-side primary vs. alternative bypass comparison (ETA, distance, and estimated fuel burn).
- **Multi-Stop Priority Planning:** Add intermediate stops between origin and destination, and reorder stop priorities via drag-and-drop or arrow controls.
- **Live Traffic Simulation:** Real-time telemetry panel simulating active corridor vehicles, road density, and average flow speed with Start / Pause / Reset controls.
- **Smart Route Loading Screen:** Animated moving-car loading overlay that appears only while routes and map data are being fetched.
- **Dual Luxury Themes:** Toggle seamlessly between **Dark Mode** (Midnight Teal) and **Light Mode** (*Warm Ivory × Champagne Gold* with **Manrope + DM Sans** typography), synced across the dashboard and history pages.
- **Search History & Replay:** SQLite-backed route history with filtering by time window, traffic level, and city—click any past search to reload it onto the map.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, Flask, Gunicorn, SQLite (`traffic_app.db`) |
| **Machine Learning** | XGBoost, Scikit-learn, Pandas, NumPy, Joblib |
| **Frontend** | HTML5, CSS3 (Dark & Warm Ivory Light Themes), JavaScript |
| **Maps & Visualization** | Leaflet.js, Google Traffic Tiles, OSRM Routing, Chart.js |

---

## Project Structure

```text
TrafficNova/
├── data/                       # Generated multi-city traffic & parking datasets
├── models/                     # Trained ML models (.pkl)
├── static/
│   └── style.css               # Responsive styles, animations & dual theme tokens
├── templates/
│   ├── index.html              # Main route planner, map & simulation dashboard
│   ├── history.html            # Filterable search history page
│   └── login.html              # Authentication page
├── backend.py                  # Flask server, API endpoints & ML inference
├── train_models.py             # Script to train road & parking models
├── generate_multicity_data.py  # Multi-city dataset generator
├── traffic_app.db              # SQLite database for users & search history
├── requirements.txt            # Python dependencies for deployment
└── README.md