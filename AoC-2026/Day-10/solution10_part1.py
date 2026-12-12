from collections import deque
from math import prod
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day10.md"


def solve_region(rows: list[str]) -> int:
    height, width = len(rows), len(rows[0])
    walkable = {
        (row, col)
        for row in range(height)
        for col in range(width)
        if rows[row][col] != "#"
    }
    unseen = set(walkable)
    region_moves = 0

    while unseen:
        start = unseen.pop()
        component = {start}
        queue = deque([start])
        robots = []
        shelters = []

        while queue:
            row, col = queue.popleft()
            tile = rows[row][col]
            if tile == "@":
                robots.append((row, col))
            elif tile == "S":
                shelters.append((row, col))

            for neighbor in (
                (row - 1, col),
                (row + 1, col),
                (row, col - 1),
                (row, col + 1),
            ):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    component.add(neighbor)
                    queue.append(neighbor)

        if not robots:
            continue
        if len(robots) != 1:
            raise ValueError(
                "This input has a connected component with multiple robots; "
                "collision-aware joint planning would be needed."
            )
        if not shelters:
            raise ValueError("A robot's connected component has no shelter")

        # With one robot in this component, BFS gives its shortest route to
        # any shelter. Other components contain different robots and shelters.
        robot = robots[0]
        distances = {robot: 0}
        queue = deque([robot])
        nearest_shelter_distance = None

        while queue:
            row, col = queue.popleft()
            if rows[row][col] == "S":
                nearest_shelter_distance = distances[(row, col)]
                break

            for neighbor in (
                (row - 1, col),
                (row + 1, col),
                (row, col - 1),
                (row, col + 1),
            ):
                if neighbor in component and neighbor not in distances:
                    distances[neighbor] = distances[(row, col)] + 1
                    queue.append(neighbor)

        if nearest_shelter_distance is None:
            raise ValueError("Could not reach a shelter from a robot")
        region_moves += nearest_shelter_distance

    return region_moves


def main() -> None:
    raw = INPUT_PATH.read_text().strip()
    regions = [block.splitlines() for block in raw.split("\n\n") if block.strip()]

    totals = []
    for index, rows in enumerate(regions, start=1):
        if not rows or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError(f"Region {index} is not a rectangular grid")
        moves = solve_region(rows)
        totals.append(moves)
        print(f"Region {index}: {moves} instructions")

    print(f"Product: {prod(totals)}")


if __name__ == "__main__":
    main()
