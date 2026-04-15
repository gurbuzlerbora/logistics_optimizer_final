# visualizer.py
# Plotting with Matplotlib and generating HTML maps with Folium.
# This file only produces visual outputs — it does not perform calculations.

import matplotlib.pyplot as plt  # Graph plotting library
import matplotlib.patches as mpatches  # For legend (description box)
import numpy as np
import folium  # Interactive map library
import os  # For working with file paths
from config import (
    COLOR_RANDOM_ROUTE, COLOR_OPTIMIZED_ROUTE,
    COLOR_DEPOT, COLOR_DELIVERY, DEPOT
)


# ===========================================================================
# SECTION 1: MATPLOTLIB GRAPHS
# ===========================================================================

def plot_route_comparison(df, random_route, optimized_route,
                          random_metrics, optimized_metrics):
    """
    Plots a side-by-side comparison of two routes.
    Left panel: random route | Right panel: optimized route
    """

    # fig: entire plot area, axes: subplots within it
    # figsize=(16, 7) → 16 inches wide, 7 inches high
    # 1 row, 2 columns → two panels side-by-side
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    # We will perform the same operation for both panels — using an inner function
    def draw_single_route(ax, route, title, route_color, metrics):
        """Draws a single route panel (inner function)."""

        # 1. Draw route lines
        # Line connecting each consecutive pair of points in the route
        for i in range(len(route) - 1):
            start_idx = route[i]
            end_idx = route[i + 1]

            # Draw line between two points
            ax.plot(
                [df.iloc[start_idx]["lon"], df.iloc[end_idx]["lon"]],  # X coordinates
                [df.iloc[start_idx]["lat"], df.iloc[end_idx]["lat"]],  # Y coordinates
                color=route_color,
                linewidth=1.5,
                alpha=0.6,  # Transparency (0=fully transparent, 1=fully opaque)
                zorder=1  # Layer order — stay below the points
            )

            # Add arrow to route (to show direction)
            # Find the midpoint and place an arrow there
            mid_lon = (df.iloc[start_idx]["lon"] + df.iloc[end_idx]["lon"]) / 2
            mid_lat = (df.iloc[start_idx]["lat"] + df.iloc[end_idx]["lat"]) / 2
            d_lon = df.iloc[end_idx]["lon"] - df.iloc[start_idx]["lon"]
            d_lat = df.iloc[end_idx]["lat"] - df.iloc[start_idx]["lat"]

            ax.annotate("",
                        xy=(mid_lon + d_lon * 0.01, mid_lat + d_lat * 0.01),
                        xytext=(mid_lon - d_lon * 0.01, mid_lat - d_lat * 0.01),
                        arrowprops=dict(arrowstyle="->", color=route_color, lw=1.2)
                        )

        # 2. Plot delivery points (excluding depot — start from index 1)
        for idx in range(1, len(df)):
            visit_order = route.index(idx)  # The order of this point in the route

            ax.scatter(
                df.iloc[idx]["lon"],
                df.iloc[idx]["lat"],
                color=COLOR_DELIVERY,
                s=80,  # Point size
                zorder=3,  # Appear above lines
                edgecolors="white",
                linewidths=0.5
            )

            # Write visit order next to the point
            ax.annotate(
                str(visit_order),
                (df.iloc[idx]["lon"], df.iloc[idx]["lat"]),
                textcoords="offset points",
                xytext=(6, 4),
                fontsize=7,
                color="darkred",
                fontweight="bold"
            )

        # 3. Mark the depot specially
        ax.scatter(
            df.iloc[0]["lon"],
            df.iloc[0]["lat"],
            color=COLOR_DEPOT,
            s=200,
            marker="*",  # Star-shaped point
            zorder=4,
            edgecolors="white",
            linewidths=0.8
        )
        ax.annotate(
            "DEPOT",
            (df.iloc[0]["lon"], df.iloc[0]["lat"]),
            textcoords="offset points",
            xytext=(8, 5),
            fontsize=8,
            color=COLOR_DEPOT,
            fontweight="bold"
        )

        # 4. Title and axis labels
        ax.set_title(
            f"{title}\n"
            f"Total Distance: {metrics['total_distance_km']} km | "
            f"Est. Time: {metrics['total_time_minutes']} minutes",
            fontsize=11,
            pad=12
        )
        ax.set_xlabel("Longitude", fontsize=9)
        ax.set_ylabel("Latitude", fontsize=9)
        ax.grid(True, alpha=0.3)  # Light background grid
        ax.tick_params(labelsize=8)

    # Left panel: random route
    draw_single_route(axes[0], random_route,
                      "Random Route", COLOR_RANDOM_ROUTE, random_metrics)

    # Right panel: optimized route
    draw_single_route(axes[1], optimized_route,
                      "Optimized Route (Greedy NN)", COLOR_OPTIMIZED_ROUTE, optimized_metrics)

    # Add Legend (description box)
    depot_patch = mpatches.Patch(color=COLOR_DEPOT, label="Depot")
    delivery_patch = mpatches.Patch(color=COLOR_DELIVERY, label="Delivery Point")
    fig.legend(handles=[depot_patch, delivery_patch],
               loc="lower center", ncol=2, fontsize=9,
               bbox_to_anchor=(0.5, -0.02))

    plt.tight_layout()  # Auto-adjust spacing between panels
    plt.savefig("route_comparison.png", dpi=150, bbox_inches="tight")
    print("[✓] Graph saved: route_comparison.png")
    plt.show()


def plot_distance_bar_chart(random_metrics, optimized_metrics, improvement):
    """
    Compares the distances of random and optimized routes using a bar chart.
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    categories = ["Random Route", "Optimized Route"]
    distances = [
        random_metrics["total_distance_km"],
        optimized_metrics["total_distance_km"]
    ]
    colors = [COLOR_RANDOM_ROUTE, COLOR_OPTIMIZED_ROUTE]

    bars = ax.bar(categories, distances, color=colors,
                  width=0.5, edgecolor="white", linewidth=0.8)

    # Write values on top of the bars
    for bar, dist in zip(bars, distances):
        ax.text(
            bar.get_x() + bar.get_width() / 2,  # X: middle of the bar
            bar.get_height() + 0.5,  # Y: top of bar + small gap
            f"{dist} km",
            ha="center", va="bottom",
            fontsize=11, fontweight="bold"
        )

    ax.set_title(
        f"Distance Comparison\n"
        f"Improvement: {improvement['improvement_pct']}% "
        f"({improvement['distance_saved_km']} km saved)",
        fontsize=12
    )
    ax.set_ylabel("Total Distance (km)", fontsize=10)
    ax.set_ylim(0, max(distances) * 1.2)  # Leave space above Y axis
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig("distance_comparison.png", dpi=150, bbox_inches="tight")
    print("[✓] Graph saved: distance_comparison.png")
    plt.show()


# ===========================================================================
# SECTION 2: FOLIUM MAP
# ===========================================================================

def create_folium_map(df, optimized_route, random_route):
    """
    Generates an interactive HTML map with Folium.
    Can be opened in a browser, allows zooming.
    """

    # Use depot coordinates as map center
    center_lat = DEPOT["lat"]
    center_lon = DEPOT["lon"]

    # Create Folium map
    # zoom_start: initial zoom level (12 = city level)
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=12,
        tiles="OpenStreetMap"
    )

    # --- Draw Optimized Route (Green) ---
    optimized_coords = []
    for idx in optimized_route:
        optimized_coords.append([df.iloc[idx]["lat"], df.iloc[idx]["lon"]])

    folium.PolyLine(
        locations=optimized_coords,
        color="green",
        weight=3,
        opacity=0.8,
        tooltip="Optimized Route"  # Text shown on hover
    ).add_to(m)

    # --- Draw Random Route (Red, Dashed) ---
    random_coords = []
    for idx in random_route:
        random_coords.append([df.iloc[idx]["lat"], df.iloc[idx]["lon"]])

    folium.PolyLine(
        locations=random_coords,
        color="red",
        weight=2,
        opacity=0.5,
        dash_array="10",  # Dashed line
        tooltip="Random Route"
    ).add_to(m)

    # --- Delivery Point Markers ---
    for idx in range(1, len(df)):
        row = df.iloc[idx]
        priority_text = "🚨 URGENT" if row["priority"] == 2 else "📦 Normal"

        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=8,
            color="white",
            fill=True,
            fill_color="orange",
            fill_opacity=0.9,
            popup=folium.Popup(
                f"<b>{row['name']}</b><br>"
                f"Weight: {row['weight_kg']} kg<br>"
                f"Priority: {priority_text}",
                max_width=200
            ),
            tooltip=row["name"]
        ).add_to(m)

    # --- Depot Marker ---
    folium.Marker(
        location=[DEPOT["lat"], DEPOT["lon"]],
        popup=folium.Popup("<b>🏭 DEPOT</b><br>Start/Finish Point", max_width=150),
        tooltip="DEPOT",
        icon=folium.Icon(color="blue", icon="home", prefix="fa")
    ).add_to(m)

    # Save to HTML file
    output_path = "route_map.html"
    m.save(output_path)
    print(f"[✓] Interactive map saved: {output_path}")
    print("    Double-click the file to open it in your browser.")

    return output_path
def print_dashboard(df, rand_metrics, opt_metrics, improvement, stats):
    """Displays the simulation results in a clean dashboard format."""
    print(f"\n{'='*60}")
    print(" 📊 PERFORMANCE DASHBOARD")
    print(f"{'='*60}")
    print(f" Total Points       : {stats['total_points']}")
    print(f" Avg. Package Weight: {stats['avg_weight']:.2f} kg")
    print("-" * 60)
    # Updated these keys to match route_optimizer.py
    print(f" [RANDOM ROUTE]     Distance: {rand_metrics['total_distance_km']:.2f} km")
    print(f" [OPTIMIZED ROUTE]  Distance: {opt_metrics['total_distance_km']:.2f} km")
    print(f" [IMPROVEMENT]      {improvement['improvement_pct']:.1f}% Savings!")
    print(f"{'='*60}\n")