# data_generator.py
# This file generates fake delivery point data for the simulation.
# Since there is no real database, we create random but logical data using numpy.

import numpy as np  # For numerical calculations and random number generation
import pandas as pd  # To create and manage tables (DataFrames)
from config import MAP_BOUNDS, NUM_DELIVERY_POINTS, RANDOM_SEED, DEPOT


# Importing settings from config.py — no need to re-write numbers here

def generate_delivery_points():
    """
    Generates random delivery points and returns a pandas DataFrame.

    What is a DataFrame? Think of it as a table with rows and columns — like an Excel sheet.
    Each row is a delivery point, and each column is a feature (lat, lon, weight, etc.)
    """

    # Fixing the random number generator — thanks to RANDOM_SEED
    # we produce the same "random" points in every run (useful for testing)
    np.random.seed(RANDOM_SEED)

    # --- Coordinate Generation ---
    # np.random.uniform(min, max, count) → generates 'count' random numbers between min and max
    latitudes = np.random.uniform(
        MAP_BOUNDS["lat_min"],
        MAP_BOUNDS["lat_max"],
        NUM_DELIVERY_POINTS
    )

    longitudes = np.random.uniform(
        MAP_BOUNDS["lon_min"],
        MAP_BOUNDS["lon_max"],
        NUM_DELIVERY_POINTS
    )

    # --- Delivery Load Generation ---
    # Assign a random weight between 1 and 50 kg for each package
    weights_kg = np.random.randint(1, 51, NUM_DELIVERY_POINTS)

    # --- Priority Level ---
    # Assign priority 1 (normal) or 2 (urgent) to each delivery point
    priorities = np.random.choice([1, 2], size=NUM_DELIVERY_POINTS, p=[0.7, 0.3])
    # p=[0.7, 0.3] → 70% normal, 30% urgent

    # --- Point Names ---
    # Generate names like "Point_1", "Point_2" ...
    # range(1, NUM+1) → sequence of numbers from 1 to NUM
    names = [f"Point_{i}" for i in range(1, NUM_DELIVERY_POINTS + 1)]
    # This is a "list comprehension" — a short loop to create a list in one line

    # --- Creating the DataFrame ---
    # Passing all columns as a dictionary to pandas
    delivery_df = pd.DataFrame({
        "name": names,  # Point names
        "lat": latitudes,  # Latitude values
        "lon": longitudes,  # Longitude values
        "weight_kg": weights_kg,  # Load weight
        "priority": priorities  # Priority (1=normal, 2=urgent)
    })

    return delivery_df


def add_depot_to_dataframe(delivery_df):
    """
    Adds the depot to the START of the delivery table.
    The depot will always be at index 0 — the route starts and ends here.
    """

    # Create a single-row DataFrame for the depot
    depot_row = pd.DataFrame({
        "name": [DEPOT["name"]],  # Square brackets → single-element list
        "lat": [DEPOT["lat"]],
        "lon": [DEPOT["lon"]],
        "weight_kg": [0],  # Depot has no load weight
        "priority": [0]  # Marking depot with priority 0
    })

    # pd.concat → joins two tables vertically
    # ignore_index=True → restarts index numbering from zero
    full_df = pd.concat([depot_row, delivery_df], ignore_index=True)

    return full_df


def get_summary_stats(delivery_df):
    """
    Returns summary statistics about the delivery data.
    This info will be used in the dashboard later.
    """

    stats = {
        "total_points": len(delivery_df) - 1,  # Point count excluding depot
        "total_weight_kg": delivery_df["weight_kg"].sum(),  # Total load (kg)
        "urgent_deliveries": (delivery_df["priority"] == 2).sum(),  # Count of urgent deliveries
        "avg_weight_kg": round(delivery_df["weight_kg"].mean(), 2)  # Average weight
    }

    return stats