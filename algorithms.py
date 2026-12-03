"""Core algorithms for the Intelligent Courier Planning System."""
import heapq

def sort_parcels(parcels):
    """Sort by priority (high first), then deadline (earliest first)."""
    return sorted(parcels, key=lambda p: (-p["priority"], p["deadline"]))

def knapsack_select(parcels, capacity):
    """0/1 Knapsack DP. Weight is package weight; value is delivery benefit."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        weight = parcels[i-1]["weight"]
        value = parcels[i-1]["value"]
        for w in range(capacity + 1):
            dp[i][w] = dp[i-1][w]
            if weight <= w:
                dp[i][w] = max(dp[i][w], value + dp[i-1][w-weight])
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i-1][w]:
            selected.append(parcels[i-1])
            w -= parcels[i-1]["weight"]
    selected.reverse()
    return selected, dp[n][capacity], dp

def dijkstra(graph, start):
    """Return shortest distances and previous-node map from start."""
    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}
    distances[start] = 0
    pq = [(0, start)]
    while pq:
        current_dist, node = heapq.heappop(pq)
        if current_dist != distances[node]:
            continue
        for neighbour, weight in graph[node].items():
            new_dist = current_dist + weight
            if new_dist < distances[neighbour]:
                distances[neighbour] = new_dist
                previous[neighbour] = node
                heapq.heappush(pq, (new_dist, neighbour))
    return distances, previous

def reconstruct_path(previous, target):
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = previous[node]
    return list(reversed(path))

def nearest_neighbor_tsp(graph, start):
    """Approximate a tour by repeatedly visiting the nearest unvisited node."""
    unvisited = set(graph.keys()) - {start}
    route = [start]
    total = 0
    current = start
    while unvisited:
        candidates = [(weight, node) for node, weight in graph[current].items()
                      if node in unvisited]
        if not candidates:
            raise ValueError(f"No connected unvisited location from {current}")
        weight, next_node = min(candidates)
        total += weight
        route.append(next_node)
        unvisited.remove(next_node)
        current = next_node
    if start in graph[current]:
        total += graph[current][start]
        route.append(start)
    return route, total
