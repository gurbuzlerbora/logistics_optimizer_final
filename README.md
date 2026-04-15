# Logistics Route Optimization Simulator

A Python portfolio project simulating delivery route optimization using the Greedy Nearest Neighbor algorithm.

## Features
- Generates random delivery points with realistic coordinates
- Implements Haversine distance formula for accurate km calculations
- Compares random vs. optimized routes
- Matplotlib visualizations and Folium interactive map output
- Terminal dashboard with improvement metrics

## Tech Stack
Python · NumPy · Pandas · Matplotlib · Folium

## Algorithm
Greedy Nearest Neighbor (TSP approximation) — visits the closest unvisited point at each step.

## Results
Typically achieves 20–40% distance reduction over random routing.

## How to Run
```bash
pip install numpy pandas matplotlib folium
python main.py
```