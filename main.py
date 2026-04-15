import config
from data_generator import generate_delivery_points, add_depot_to_dataframe, get_summary_stats
from route_optimizer import (
    build_distance_matrix, random_route, greedy_nearest_neighbor,
    calculate_route_metrics, calculate_improvement
)
from visualizer import (
    print_dashboard, plot_route_comparison,
    plot_distance_bar_chart, create_folium_map
)


def print_section(title):
    """Helper function: Beautifies terminal output sections."""
    print(f"\n{'=' * 60}")
    print(f" {title}")
    print(f"{'=' * 60}")


def get_user_settings():
    """Interactively gets simulation settings from the user."""
    print_section("⚙️  SIMULATION SETTINGS")
    print("  Press Enter to accept the default values.\n")

    # --- Number of Delivery Points ---
    try:
        n = input("  Number of delivery points? (default: 12, max: 30): ").strip()
        num_points = int(n) if n else 12
        num_points = max(4, min(30, num_points))
    except ValueError:
        num_points = 12

    # --- Vehicle Speed ---
    try:
        s = input("  Vehicle speed km/h? (default: 40): ").strip()
        speed = int(s) if s else 40
    except ValueError:
        speed = 40

    # --- Seed (Randomness Control) ---
    try:
        sd = input("  Random Seed (Enter a number for same results, leave empty for random): ").strip()
        seed = int(sd) if sd else None
    except ValueError:
        seed = None

    return num_points, speed, seed


def main():
    # 1. Initialization and Settings
    print_section("🚀 LOGISTICS ROUTE OPTIMIZATION SIMULATOR")
    print("  THWS Business & Engineering — Portfolio Project by Bora Gurbuzler")

    num_points, speed, seed = get_user_settings()

    # 2. Update config values at runtime (The key to interactivity)
    config.NUM_DELIVERY_POINTS = num_points
    config.VEHICLE_SPEED_KMH = speed
    config.RANDOM_SEED = seed

    # 3. Data Generation
    print("\n[1/4] Generating delivery data...")
    delivery_df = generate_delivery_points()
    full_df = add_depot_to_dataframe(delivery_df)
    stats = get_summary_stats(full_df)

    # 4. Distance Calculation and Algorithms
    print("[2/4] Calculating routes...")
    dist_matrix = build_distance_matrix(full_df)
    rand_route = random_route(full_df)
    opt_route = greedy_nearest_neighbor(full_df, dist_matrix)

    # 5. Performance Metrics
    print("[3/4] Running final analytics...")
    rand_metrics = calculate_route_metrics(rand_route, dist_matrix)
    opt_metrics = calculate_route_metrics(opt_route, dist_matrix)
    improvement = calculate_improvement(rand_metrics, opt_metrics)

    # 6. Print Results (Dashboard)
    print_dashboard(full_df, rand_metrics, opt_metrics, improvement, stats)

    # 7. Visualization
    print_section("🎨 STARTING VISUALIZATION")
    print("  Generating charts and maps, please wait...")

    plot_route_comparison(full_df, rand_route, opt_route, rand_metrics, opt_metrics)
    plot_distance_bar_chart(rand_metrics, opt_metrics, improvement)
    create_folium_map(full_df, opt_route, rand_route)

    print("\n✅ Process completed successfully! You can check the output files now, man.")


if __name__ == "__main__":
    main()