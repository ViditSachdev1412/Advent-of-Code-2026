from collections import deque
from math import isqrt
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


side = isqrt(len(graph)) - 1
if (side + 1) ** 2 != len(graph):
    raise ValueError("The number of lights is not a square")

corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
if len(corners) != 4:
    raise ValueError(f"Expected four grid corners, found {len(corners)}")

origin = corners[0]
distance_from_origin = bfs_distances(origin)
adjacent_corners = [
    corner
    for corner in corners
    if corner != origin and distance_from_origin[corner] == side
]
if len(adjacent_corners) != 2:
    raise ValueError("Could not identify the two corners adjacent to the origin")

# Use one adjacent corner as the positive x-axis; the other axis is perpendicular.
x_corner = adjacent_corners[0]
distance_from_x_corner = bfs_distances(x_corner)
coordinates = {}
for light in graph:
    x_numerator = distance_from_origin[light] - distance_from_x_corner[light] + side
    if x_numerator % 2:
        raise ValueError(f"Inconsistent grid distances for light {light}")
    x = x_numerator // 2
    y = distance_from_origin[light] - x
    coordinates[light] = (x, y)

# Match internal coordinates to the provided coordinates using the square's
# eight rotations/reflections and the translation fixed by light 1.
known = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}
solution = None
for swap_axes in (False, True):
    for sign_x in (-1, 1):
        for sign_y in (-1, 1):
            def orient(point):
                x, y = point
                if swap_axes:
                    x, y = y, x
                return sign_x * x, sign_y * y

            first_internal = orient(coordinates[1])
            offset = (
                known[1][0] - first_internal[0],
                known[1][1] - first_internal[1],
            )

            if all(
                (
                    orient(coordinates[light])[0] + offset[0],
                    orient(coordinates[light])[1] + offset[1],
                ) == target
                for light, target in known.items()
            ):
                solution = (orient, offset)
                break
        if solution:
            break
    if solution:
        break

if solution is None:
    raise ValueError("The reference lights do not match any grid orientation")

orient, offset = solution
x, y = orient(coordinates[2026])
print(f"{x + offset[0]},{y + offset[1]}")
