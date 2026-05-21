from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from datetime import datetime, UTC
import random
import time
import math
import os
from flask import Flask
from threading import Thread

# -----------------------------------
# Flask App (Render requires open port)
# -----------------------------------
app = Flask(__name__)

@app.route("/")
def home():
    return "Drone simulator running (PRODUCTION SAFE)"

# -----------------------------------
# MongoDB Connection
# -----------------------------------
MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000,
    connectTimeoutMS=5000,
    retryWrites=True
)

db = client["drone_monitoring"]

# NEW COLLECTION
collection = db["drone_telemetry2"]

# -----------------------------------
# CONFIGURATION
# -----------------------------------
TOKYO_LAT = 35.6764
TOKYO_LON = 139.6500

# Reset data every 15 minutes
RESET_INTERVAL = 1800

# Insert cycle every 3 seconds
WRITE_INTERVAL = 3

# -----------------------------------
# INITIAL DRONES
# -----------------------------------
def create_initial_drones():
    return [

        {
            "drone_id": "DR001",
            "lat": 36.5000,
            "lon": 141.2000,
            "speed": 120
        },

        {
            "drone_id": "DR002",
            "lat": 35.9000,
            "lon": 140.8000,
            "speed": 100
        },

        {
            "drone_id": "DR003",
            "lat": 36.1000,
            "lon": 140.3000,
            "speed": 140
        },

        {
            "drone_id": "DR004",
            "lat": 35.3000,
            "lon": 139.9000,
            "speed": 110
        },

        {
            "drone_id": "DR005",
            "lat": 36.8000,
            "lon": 140.7000,
            "speed": 130
        }

    ]

# -----------------------------------
# DISTANCE CALCULATION
# -----------------------------------
def calculate_distance(lat1, lon1, lat2, lon2):
    return math.sqrt((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2) * 111

# -----------------------------------
# SAFE INSERT
# -----------------------------------
def safe_insert(document):

    try:

        result = collection.insert_one(document)

        print(
            f"Inserted: {document['drone_id']} | "
            f"{document['threat_level']} | "
            f"{result.inserted_id}"
        )

    except (ServerSelectionTimeoutError, PyMongoError) as e:

        print("MongoDB Insert Failed:", e)

        # small retry delay
        time.sleep(2)

# -----------------------------------
# MAIN SIMULATOR
# -----------------------------------
def run_simulator():

    print("🚀 Simulator started (PRODUCTION SAFE MODE)")

    drones = create_initial_drones()

    start_time = time.time()

    while True:

        try:

            # -----------------------------------
            # RESET EVERY 15 MINUTES
            # -----------------------------------
            if time.time() - start_time > RESET_INTERVAL:

                print("♻ Resetting telemetry system...")

                collection.delete_many({})

                drones = create_initial_drones()

                start_time = time.time()

                print("✅ Reset completed")

            # -----------------------------------
            # UPDATE EACH DRONE
            # -----------------------------------
            for drone in drones:

                # Curved/random movement toward Tokyo
                drone["lat"] += (
                    (TOKYO_LAT - drone["lat"]) * 0.01
                ) + random.uniform(-0.003, 0.003)

                drone["lon"] += (
                    (TOKYO_LON - drone["lon"]) * 0.01
                ) + random.uniform(-0.003, 0.003)

                # Speed variation
                drone["speed"] += random.uniform(-2, 2)

                # Prevent unrealistic speed
                if drone["speed"] < 50:
                    drone["speed"] = 50

                # Distance calculation
                distance = calculate_distance(
                    drone["lat"],
                    drone["lon"],
                    TOKYO_LAT,
                    TOKYO_LON
                )

                # ETA calculation
                eta = (
                    distance / drone["speed"]
                ) * 60

                # -----------------------------------
                # THREAT LOGIC
                # -----------------------------------
                if distance < 20:
                    threat = "Critical"

                elif distance < 50:
                    threat = "High"

                elif distance < 100:
                    threat = "Medium"

                else:
                    threat = "Low"

                # -----------------------------------
                # DOCUMENT
                # -----------------------------------
                document = {

                    # Drone identity
                    "drone_id": drone["drone_id"],

                    # Timestamp
                    "timestamp": datetime.now(UTC),

                    # Location
                    "latitude": round(drone["lat"], 6),
                    "longitude": round(drone["lon"], 6),

                    "city_target": random.choice([
                        "Tokyo",
                        "Osaka",
                        "Yokohama"
                    ]),

                    # Movement
                    "speed_kmh": round(drone["speed"], 2),

                    "altitude_m": random.randint(
                        100,
                        1200
                    ),

                    "distance_to_tokyo_km": round(
                        distance,
                        2
                    ),

                    "eta_minutes": round(
                        eta,
                        2
                    ),

                    # Threat metrics
                    "threat_level": threat,

                    "threat_score": random.randint(
                        1,
                        100
                    ),

                    "payload_risk": random.randint(
                        1,
                        10
                    ),

                    "restricted_zone": random.choice([
                        True,
                        False
                    ]),

                    # Drone intelligence
                    "drone_type": random.choice([
                        "Commercial",
                        "Unknown",
                        "Military",
                        "Hobby",
                        "Autonomous"
                    ]),

                    # Technical telemetry
                    "signal_strength": random.randint(
                        60,
                        100
                    ),

                    "battery_level": random.randint(
                        20,
                        100
                    ),

                    # Security operations
                    "detection_confidence": round(
                        random.uniform(70, 99),
                        2
                    ),

                    "response_time_sec": random.randint(
                        10,
                        300
                    ),

                    "intercept_status": random.choice([
                        "Monitoring",
                        "Tracking",
                        "Intercepted",
                        "Escaped"
                    ])
                }

                # Insert safely
                safe_insert(document)

            # -----------------------------------
            # WAIT
            # -----------------------------------
            time.sleep(WRITE_INTERVAL)

        except Exception as e:

            print("SIMULATOR LOOP ERROR:", e)

            time.sleep(3)

# -----------------------------------
# START BACKGROUND THREAD
# -----------------------------------
def start_simulator():

    simulator_thread = Thread(
        target=run_simulator,
        daemon=True
    )

    simulator_thread.start()

start_simulator()

# -----------------------------------
# RENDER WEB SERVICE
# -----------------------------------
port = int(os.environ.get("PORT", 10000))

app.run(
    host="0.0.0.0",
    port=port
)