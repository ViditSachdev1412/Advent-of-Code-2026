from collections import deque
from pathlib import Path

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day6.md"
graph: dict[int, set[int]] = {}

for line in input_path.read_text().splitlines():
    line = line.strip()
    if not line:
        continue

    light_text, neighbors_text = line.split("-", 1)
    light = int(light_text)
    graph.setdefault(light, set())

    if neighbors_text:
        for neighbor_text in neighbors_text.split(","):
            neighbor = int(neighbor_text)
            graph.setdefault(neighbor, set())
            graph[light].add(neighbor)
            graph[neighbor].add(light)


def bfs_distances(start: int) -> dict[int, int]:
    distances = {start: 0}
    queue = deque([start])

    while queue:
        light = queue.popleft()
        for neighbor in graph[light]:
            if neighbor not in distances:
                distances[neighbor] = distances[light] + 1
                queue.append(neighbor)

    return distances


# The four degree-2 lights are the grid's corners. In a rectangular grid,
# the farthest light from any position is always one of the corners.
corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
if len(corners) != 4:
    raise ValueError(f"Expected four grid corners, found {len(corners)}")

farthest_corner_distance = {light: 0 for light in graph}
for corner in corners:
    distances = bfs_distances(corner)
    if len(distances) != len(graph):
        raise ValueError("The light graph is disconnected")
    for light, distance in distances.items():
        farthest_corner_distance[light] = max(
            farthest_corner_distance[light], distance
        )

best_distance = min(farthest_corner_distance.values())
centers = [
    light
    for light, distance in farthest_corner_distance.items()
    if distance == best_distance
]
if len(centers) != 1:
    raise ValueError(f"Expected one center light, found {centers}")

print(centers[0])
