"""Integrated Intelligent Courier Planning System.
Run: python main.py
Optional: python main.py --capacity 18
"""
import argparse, json, time, csv
from pathlib import Path
from algorithms import sort_parcels, knapsack_select, dijkstra, reconstruct_path, nearest_neighbor_tsp

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "parcels.json"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["parcels"], data["graph"], data["depot"]

def main():
    parser = argparse.ArgumentParser(description="Intelligent Courier Planning System")
    parser.add_argument("--capacity", type=int, default=18, help="Vehicle weight capacity")
    args = parser.parse_args()
    parcels, graph, depot = load_data()

    t0 = time.perf_counter()
    prioritized = sort_parcels(parcels)
    sort_ms = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    selected, best_value, dp = knapsack_select(prioritized, args.capacity)
    knapsack_ms = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    distances, previous = dijkstra(graph, depot)
    dijkstra_ms = (time.perf_counter() - t0) * 1000

    # Delivery stops are the locations associated with selected parcels.
    stops = list(dict.fromkeys([p["destination"] for p in selected]))
    route_graph = {node: {} for node in [depot] + stops}
    # Use Dijkstra shortest-path distances between all required stops to build
    # a complete metric graph, so route planning can compare reachable stops.
    required = [depot] + [s for s in stops if s != depot]
    pair_dist = {}
    pair_paths = {}
    for source in required:
        d, prev = dijkstra(graph, source)
        for target in required:
            if source != target:
                pair_dist[(source, target)] = d[target]
                pair_paths[(source, target)] = reconstruct_path(prev, target)
    for a in required:
        for b in required:
            if a != b:
                route_graph[a][b] = pair_dist[(a, b)]

    t0 = time.perf_counter()
    if len(required) > 1:
        route, route_distance = nearest_neighbor_tsp(route_graph, depot)
    else:
        route, route_distance = [depot, depot], 0
    tsp_ms = (time.perf_counter() - t0) * 1000

    # Expand approximate tour legs into actual graph paths.
    expanded = []
    for a, b in zip(route[:-1], route[1:]):
        leg = pair_paths.get((a, b), [a, b])
        expanded.extend(leg if not expanded else leg[1:])
    if not expanded:
        expanded = [depot]

    result = {
        "capacity": args.capacity,
        "prioritized_parcels": prioritized,
        "selected_parcels": selected,
        "total_weight": sum(p["weight"] for p in selected),
        "total_value": best_value,
        "shortest_distances_from_depot": distances,
        "route_stops": route,
        "expanded_route": expanded,
        "route_distance": route_distance,
        "runtime_ms": {
            "sorting": sort_ms, "knapsack_dp": knapsack_ms,
            "dijkstra": dijkstra_ms, "tsp_approximation": tsp_ms
        }
    }
    with open(OUT/"results.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    with open(OUT/"runtime.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Algorithm", "Runtime (milliseconds)"])
        for k, v in result["runtime_ms"].items():
            writer.writerow([k, f"{v:.6f}"])

    print("=" * 68)
    print("          INTELLIGENT COURIER PLANNING SYSTEM")
    print("=" * 68)
    print(f"Depot: {depot} | Vehicle capacity: {args.capacity} kg")
    print("\nPHASE 1 & 2: PRIORITY SORTING AND PACKAGE SELECTION")
    print("-" * 68)
    print(f"{'ID':<7}{'Destination':<15}{'Priority':<10}{'Weight':<10}{'Value':<8}")
    for p in prioritized:
        print(f"{p['id']:<7}{p['destination']:<15}{p['priority']:<10}{p['weight']:<10}{p['value']:<8}")
    print("\nSelected packages (0/1 Knapsack DP):")
    for p in selected:
        print(f"  {p['id']} -> {p['destination']} | {p['weight']} kg | value {p['value']}")
    print(f"Total selected weight: {result['total_weight']} kg / {args.capacity} kg")
    print(f"Maximum total value: {best_value}")
    print("\nPHASE 3: SHORTEST PATH AND DELIVERY ROUTE")
    print("-" * 68)
    print("Shortest distances from depot:")
    for node, dist in distances.items():
        print(f"  {node}: {dist} km")
    print("Approximate delivery tour:", " -> ".join(route))
    print("Expanded road path:", " -> ".join(expanded))
    print(f"Approximate total route distance: {route_distance} km")
    print("\nPHASE 4: ALGORITHM RUNTIME")
    print("-" * 68)
    for name, ms in result["runtime_ms"].items():
        print(f"{name.replace('_', ' ').title():<25}: {ms:.6f} ms")
    print("\nPHASE 5: RESULT")
    print("-" * 68)
    print("Planning completed successfully. Detailed results saved in outputs/results.json")
    print("=" * 68)

if __name__ == "__main__":
    main()
