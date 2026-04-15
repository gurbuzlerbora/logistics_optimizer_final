# config.py
# This file stores all project settings and constant values.
# If you want to change a constant value, simply edit this file.

# --- Map Settings ---
# Geographic boundaries for delivery points (Coordinates around Istanbul)
MAP_BOUNDS = {
    "lat_min": 40.85,   # Southernmost latitude
    "lat_max": 41.15,   # Northernmost latitude
    "lon_min": 28.70,   # Westernmost longitude
    "lon_max": 29.20    # Easternmost longitude
}

# --- Simulation Settings ---
NUM_DELIVERY_POINTS = 12   # Number of delivery points to be created (depot excluded)
RANDOM_SEED = None           # Seed value for random number generator
                           # Same seed = same result in every run (reproducibility)

# --- Araç Ayarları ---
VEHICLE_SPEED_KMH = 40     # Average vehicle speed (km/h)
                           # Hypothetical value considering city traffic

# --- Depot Info ---
# Depot: central point where the driver starts and ends the day
DEPOT = {
    "name": "Depot (Start)",
    "lat": 41.01,           # Depot's latitude coordinate
    "lon": 28.95            # Depot's longitude coordinate
}

# --- Visualization Colors ---
COLOR_RANDOM_ROUTE = "red"       # Random (bad) route color
COLOR_OPTIMIZED_ROUTE = "green"  # Optimized (good) route color
COLOR_DEPOT = "blue"             # Depot point color
COLOR_DELIVERY = "orange"        # Delivery point color