# data_generator.py
# This file generates delivery point data dynamically.
# It now pulls values directly from config at runtime.

import numpy as np
import pandas as pd
import config  # We import the whole module to stay dynamic


def generate_delivery_points():
    """
    Generates random delivery points using the current config values.
    By using config.VARIABLE, we ensure that changes made in main.py are reflected here.
    """

    # Set the seed from config (could be a number or None)
    np.random.seed(config.RANDOM_SEED)

    # Generate latitudes and longitudes based on current NUM_DELIVERY_POINTS
    latitudes = np.random.uniform(
        config.MAP_BOUNDS["lat_min"],
        config.MAP_BOUNDS["lat_max"],
        config.NUM_DELIVERY_POINTS
    )

    longitudes = np.random.uniform(
        config.MAP_BOUNDS["lon_min"],
        config.MAP_BOUNDS["lon_max"],
        config.NUM_DELIVERY_POINTS
    )

    # Generate weights and priorities
    weights_kg = np.random.randint(1, 51, config.NUM_DELIVERY_POINTS)
    priorities = np.random.choice([1, 2], size=config.NUM_DELIVERY_POINTS, p=[0.7, 0.3])

    # Point names
    names = [f"Point_{i}" for i in range(1, config.NUM_DELIVERY_POINTS + 1)]

    # Create the DataFrame
    delivery_df = pd.DataFrame({
        "name": names,
        "lat": latitudes,
        "lon": longitudes,
        "weight_kg": weights_kg,
        "priority": priorities
    })

    return delivery_df


def add_depot_to_dataframe(delivery_df):
    """Adds the depot coordinates from config to the top of the table."""
    depot_row = pd.DataFrame({
        "name": [config.DEPOT["name"]],
        "lat": [config.DEPOT["lat"]],
        "lon": [config.DEPOT["lon"]],
        "weight_kg": [0],
        "priority": [0]
    })

    full_df = pd.concat([depot_row, delivery_df], ignore_index=True)
    return full_df


def get_summary_stats(delivery_df):
    """
    Calculates statistics for the dashboard.
    Ensures that keys match what visualizer.py expects.
    """
    # Exclude depot (index 0) for delivery-specific metrics
    deliveries = delivery_df[delivery_df['priority'] != 0]

    stats = {
        "total_points": len(deliveries),
        "avg_weight": round(deliveries["weight_kg"].mean(), 2),
        "total_weight": round(deliveries["weight_kg"].sum(), 2),
        "urgent_deliveries": (deliveries["priority"] == 2).sum()
    }
    return stats