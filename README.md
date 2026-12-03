# Intelligent Courier Planning System
## DSA Capstone Project (Python)

### Overview
This project plans a courier delivery trip using parcel prioritization, 0/1 Knapsack Dynamic Programming, Dijkstra's shortest path, and a Nearest Neighbour TSP approximation.

### Requirements
- Python 3.9 or newer
- Matplotlib (only needed to regenerate graphs): `pip install matplotlib`

### Run
```bash
python main.py
```
Change the vehicle capacity:
```bash
python main.py --capacity 18
```

### Project structure
- `main.py` – integrated application and report output
- `algorithms.py` – sorting, knapsack, Dijkstra and TSP algorithms
- `data/parcels.json` – sample parcels and road network
- `outputs/` – generated result JSON, runtime CSV and graphs
- `screenshots/` – terminal-style captures of actual program output and graph evidence
- `Final_Report.pdf` – final written report

### Algorithm notes
1. Sorting: descending priority, then earliest deadline.
2. 0/1 Knapsack: maximizes total parcel value under the vehicle capacity.
3. Dijkstra: computes shortest distances in the weighted road graph.
4. Nearest Neighbour TSP: approximates a round trip by repeatedly selecting the nearest unvisited delivery stop.

### Important
The dataset is illustrative and synthetic. Replace parcel and road-network values with real data before operational use. TSP nearest-neighbour is an approximation and does not guarantee the globally optimal tour.
