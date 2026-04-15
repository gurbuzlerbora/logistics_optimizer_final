# main.py
# The main execution file of the project.
# Imports all modules, calls them in sequence, and displays the results.
# Simply run this file — everything starts here.

import pandas as pd

# Importing our custom-made modules
from data_generator import generate_delivery_points, add_depot_to_dataframe, get_summary_stats
from route_optimizer import (
    build_distance_matrix,
    random_route,
    greedy_nearest_neighbor,
    calculate_route_metrics,
    calculate_improvement
)
from visualizer import (
    plot_route_comparison,
    plot_distance_bar_chart,
    create_folium_map
)


def print_section(title):
    """Helper function to print a section header for readability."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_dashboard(df, random_metrics, optimized_metrics, improvement, stats):
    """
    Displays a nice summary dashboard in the terminal.
    All key results are printed here.
    """
    print_section("📊 DATA SUMMARY")
    print(f"  Total Delivery Points : {stats['total_points']}")
    print(f"  Total Load            : {stats['total_weight_kg']} kg")
    print(f"  Urgent Deliveries     : {stats['urgent_deliveries']}")
    print(f"  Avg. Package Weight   : {stats['avg_weight_kg']} kg")

    print_section("🎲 RANDOM ROUTE RESULTS")
    print(f"  Total Distance : {random_metrics['total_distance_km']} km")
    print(f"  Est. Time      : {random_metrics['total_time_hours']} hours "
          f"({random_metrics['total_time_minutes']} minutes)")

    print_section("✅ OPTIMIZED ROUTE RESULTS")
    print(f"  Total Distance : {optimized_metrics['total_distance_km']} km")
    print(f"  Est. Time      : {optimized_metrics['total_time_hours']} hours "
          f"({optimized_metrics['total_time_minutes']} minutes)")

    print_section("📈 IMPROVEMENT ANALYSIS")
    print(f"  Distance Saved    : {improvement['distance_saved_km']} km")
    print(f"  Improvement Rate  : {improvement['improvement_pct']}%")

    # Visual savings bar (ASCII art)
    bar_length = 30
    filled = int(improvement['improvement_pct'] / 100 * bar_length)
    bar = "█" * filled + "░" * (bar_length - filled)
    print(f"  [{bar}] {improvement['improvement_pct']}%")

    print_section("📋 DELIVERY POINTS TABLE")
    # Show only delivery points (excluding depot — index 0)
    display_df = df.iloc[1:].copy()
    display_df["priority_label"] = display_df["priority"].map({1: "Normal", 2: "URGENT"})
    display_df = display_df[["name", "lat", "lon", "weight_kg", "priority_label"]]
    display_df.columns = ["Point", "Latitude", "Longitude", "Weight(kg)", "Priority"]
    print(display_df.to_string(index=False))
    # .to_string(index=False) → prints table with nice columns without row numbers

    print("\n" + "=" * 60)
    print("  Simulation Complete!")
    print("  Generated Files:")
    print("    - route_comparison.png    → Route comparison graph")
    print("    - distance_comparison.png → Distance bar chart")
    print("    - route_map.html          → Interactive map (open in browser)")
    print("=" * 60 + "\n")


# ===========================================================================
# MAIN PROGRAM FLOW
# ===========================================================================

def main():
    """
    The main function of the program. Runs all steps in sequence.

    In Python, it is called inside the if __name__ == "__main__" block.
    This ensures that if this file is imported by another file,
    main() doesn't run automatically — it only runs when executed directly.
    """

    # STEP 1: Generate Data
    print_section("🚀 LOGISTICS ROUTE OPTIMIZATION SIMULATOR")
    print("  THWS Business & Engineering — Portfolio Project")
    print("  Generating data...")

    delivery_df = generate_delivery_points()
    full_df = add_depot_to_dataframe(delivery_df)
    stats = get_summary_stats(full_df)

    print(f"  ✓ {stats['total_points']} delivery points created.")

    # STEP 2: Create Distance Matrix
    print("  Calculating distance matrix...")
    dist_matrix = build_distance_matrix(full_df)
    print(f"  ✓ {len(full_df)}x{len(full_df)} matrix completed.")

    # STEP 3: Calculate Routes
    print("  Calculating routes...")
    rand_route = random_route(full_df)
    opt_route = greedy_nearest_neighbor(full_df, dist_matrix)
    print("  ✓ Random and optimized routes are ready.")

    # STEP 4: Calculate Metrics
    rand_metrics = calculate_route_metrics(rand_route, dist_matrix)
    opt_metrics = calculate_route_metrics(opt_route, dist_matrix)
    improvement = calculate_improvement(rand_metrics, opt_metrics)

    # STEP 5: Print Dashboard
    print_dashboard(full_df, rand_metrics, opt_metrics, improvement, stats)

    # STEP 6: Create Visuals
    print_section("🎨 VISUALIZATION")
    print("  Plotting route comparison graph...")
    plot_route_comparison(full_df, rand_route, opt_route, rand_metrics, opt_metrics)

    print("  Plotting distance bar chart...")
    plot_distance_bar_chart(rand_metrics, opt_metrics, improvement)

    print("  Generating interactive map...")
    create_folium_map(full_df, opt_route, rand_route)


# Call the main() function when the Python file is run directly
if __name__ == "__main__":
    main()