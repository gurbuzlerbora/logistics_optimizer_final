# route_optimizer.py
# The algorithm engine of the project.
# Calculates two different routes:
#    1. Random route (for comparison)
#    2. Greedy optimization: go to the nearest point at each step

import numpy as np
import pandas as pd
from config import VEHICLE_SPEED_KMH


# ===========================================================================
# SECTION 1: DISTANCE CALCULATION
# ===========================================================================

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculates the actual surface distance between two coordinate points in km.

    Haversine formula: Calculates arc distance since the Earth is a sphere.
    Standard method used in GPS applications.

    Parameters:
        lat1, lon1: Lat/Lon of the first point
        lat2, lon2: Lat/Lon of the second point

    Returns:
        Distance in kilometers (float)
    """
    R = 6371  # Earth's radius (km)

    # Convert coordinate differences to radians
    # np.radians() → converts degrees to radians (required for trigonometry)
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)

    lat1_rad = np.radians(lat1)
    lat2_rad = np.radians(lat2)

    # Haversine formula
    a = (np.sin(dlat / 2) ** 2 +
         np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2) ** 2)

    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

    distance_km = R * c
    return distance_km


def build_distance_matrix(df):
    """
    Creates a matrix containing distances between all points.

    What is a matrix? A table where rows and columns represent point indices.
    E.g., matrix[0][3] → distance from point 0 to point 3.

    Calculated once and reused for efficiency.
    """
    n = len(df)  # Total number of points (including depot)

    # Create an n x n matrix filled with zeros
    # np.zeros((row, col)) → a numpy array with all 0.0 values
    distance_matrix = np.zeros((n, n))

    # Calculate distance for every pair of points
    # Nested loops: iterates through all j for every i
    for i in range(n):
        for j in range(n):
            if i != j:  # Skip if calculating distance to self
                distance_matrix[i][j] = haversine_distance(
                    df.iloc[i]["lat"], df.iloc[i]["lon"],
                    df.iloc[j]["lat"], df.iloc[j]["lon"]
                )
                # df.iloc[i] → get the i-th row of the table

    return distance_matrix


# ===========================================================================
# SECTION 2: ROUTING ALGORITHMS
# ===========================================================================

def random_route(df):
    """
    Generates a route that visits delivery points in a random order.
    This is the 'bad' route — used to show how much improvement optimization provides.

    Returns: A list of point indices like [0, 3, 7, 1, 5, ...]
             Always starts and ends with 0 (depot).
    """
    n = len(df)

    # Take indices from 1 to n-1 (0 = depot, exclude it)
    delivery_indices = list(range(1, n))

    # Shuffle the list randomly — np.random.shuffle() modifies list in place
    np.random.shuffle(delivery_indices)

    # Add 0 (depot) to start and end: [0, ...random sequence..., 0]
    route = [0] + delivery_indices + [0]

    return route


def greedy_nearest_neighbor(df, distance_matrix):
    """
    Greedy Nearest Neighbor algorithm.

    Logic: At each step, go to the nearest unvisited point.
    Not a perfect solution but very fast and usually yields good results.
    A professional approach for large-scale problems.

    Steps:
        1. Start from the depot (index 0)
        2. Find the nearest unvisited point
        3. Go to that point, mark as visited
        4. Repeat until all points are visited
        5. Return to the depot
    """
    n = len(df)

    visited = [False] * n  # Visit status for each point (all False initially)
    route = [0]  # Route starts at 0 (depot)
    visited[0] = True  # Mark depot as visited

    current = 0  # Our current location index

    # Loop n-1 times: visit all points except the depot
    for _ in range(n - 1):

        best_next = -1  # Best next point (not found yet)
        best_distance = float("inf")  # Best distance (start at infinity)

        # Search all points to find the nearest unvisited one
        for j in range(n):
            if not visited[j]:  # Is it unvisited?
                dist = distance_matrix[current][j]
                if dist < best_distance:  # Is it the shortest found so far?
                    best_distance = dist
                    best_next = j

        # Go to the nearest point
        route.append(best_next)
        visited[best_next] = True
        current = best_next  # Update current location

    # All points finished, return to depot
    route.append(0)

    return route


# ===========================================================================
# SECTION 3: ROUTE ANALYSIS
# ===========================================================================

def calculate_route_metrics(route, distance_matrix):
    """
    Calculates total distance and estimated travel time for a route.

    Parameters:
        route: Index list like [0, 3, 7, 1, ...]
        distance_matrix: Pre-calculated distance table

    Returns:
        total_distance_km: total path (km)
        total_time_hours: estimated time (hours)
        total_time_minutes: estimated time (minutes)
    """
    total_distance = 0.0

    # Sum distance for each consecutive pair of points in the route
    # zip(route, route[1:]) → creates pairs like [(0,3), (3,7), (7,1), ...]
    for current_idx, next_idx in zip(route, route[1:]):
        total_distance += distance_matrix[current_idx][next_idx]

    # Time calculation: time = distance / speed
    total_time_hours = total_distance / VEHICLE_SPEED_KMH
    total_time_minutes = total_time_hours * 60

    return {
        "total_distance_km": round(total_distance, 2),
        "total_time_hours": round(total_time_hours, 2),
        "total_time_minutes": round(total_time_minutes, 1)
    }


def calculate_improvement(random_metrics, optimized_metrics):
    """
    Calculates percentage improvement between two routes.
    Improvement = (random - optimized) / random * 100
    """
    random_dist = random_metrics["total_distance_km"]
    optimized_dist = optimized_metrics["total_distance_km"]

    improvement_pct = ((random_dist - optimized_dist) / random_dist) * 100
    distance_saved_km = random_dist - optimized_dist

    return {
        "improvement_pct": round(improvement_pct, 1),
        "distance_saved_km": round(distance_saved_km, 2)
    }