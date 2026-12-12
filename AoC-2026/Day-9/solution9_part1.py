from collections import deque
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day9.md"

# Directions are north, east, south, west.
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPPOSITE = (2, 3, 0, 1)
CONNECTIONS = {
    "|": frozenset((0, 2)),       # north, south
    "-": frozenset((1, 3)),       # east, west
    "F": frozenset((1, 2)),       # east, south
    "7": frozenset((2, 3)),       # south, west
    "L": frozenset((0, 1)),       # north, east
    "J": frozenset((0, 3)),       # north, west
    "#": frozenset(),
}
PRINT_COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def main() -> None:
    rows = [line.strip() for line in INPUT_PATH.read_text().splitlines() if line.strip()]
    if not rows or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("The input must be a non-empty rectangular board")

    height, width = len(rows), len(rows[0])
    original = "".join(rows)
    domains = []
    all_shapes = set(PRINT_COST)

    for tile in original:
        if tile == ".":
            domains.append(set(all_shapes))
        elif tile in CONNECTIONS:
            domains.append({tile})
        else:
            raise ValueError(f"Unexpected board tile: {tile!r}")

    neighbors = [[-1] * 4 for _ in range(height * width)]
    for row in range(height):
        for col in range(width):
            cell = row * width + col
            for direction, (dr, dc) in enumerate(DIRECTIONS):
                nr, nc = row + dr, col + dc
                if 0 <= nr < height and 0 <= nc < width:
                    neighbors[cell][direction] = nr * width + nc
                else:
                    # A trace cannot connect off the edge of the board.
                    domains[cell] = {
                        shape for shape in domains[cell]
                        if direction not in CONNECTIONS[shape]
                    }

    if any(not domain for domain in domains):
        raise ValueError("A fixed trace points off the board")

    queue = deque(
        (cell, direction)
        for cell in range(height * width)
        for direction in range(4)
        if neighbors[cell][direction] != -1
    )
    checks = 0
    deduced = 0
    print(f"Loaded {height}x{width} board. Propagating trace constraints...")

    while queue:
        cell, direction = queue.popleft()
        neighbor = neighbors[cell][direction]
        checks += 1
        other_direction = OPPOSITE[direction]

        supported = {
            shape
            for shape in domains[cell]
            if any(
                (direction in CONNECTIONS[shape])
                == (other_direction in CONNECTIONS[other_shape])
                for other_shape in domains[neighbor]
            )
        }

        if supported == domains[cell]:
            continue
        if not supported:
            raise ValueError(
                f"Contradictory trace constraints near row {cell // width}, "
                f"column {cell % width}"
            )

        domains[cell] = supported
        if original[cell] == "." and len(supported) == 1:
            deduced += 1
            if deduced % 500 == 0:
                print(f"  Deduced {deduced} damaged tiles so far...")

        # A changed cell may remove support from each of its other neighbors.
        for direction_from_cell, other_neighbor in enumerate(neighbors[cell]):
            if other_neighbor != -1 and other_neighbor != neighbor:
                queue.append((other_neighbor, OPPOSITE[direction_from_cell]))

    repaired = [
        next(iter(domain)) if len(domain) == 1 else "."
        for domain in domains
    ]
    unresolved = sum(tile == "." for tile in repaired)

    total_time = 0
    for index, tile in enumerate(repaired):
        if tile in PRINT_COST:
            row, col = divmod(index, width)
            position_factor = 1 + row + 1000 * col
            total_time += PRINT_COST[tile] * position_factor

    print(
        f"Propagation complete: {checks} constraint checks; "
        f"{deduced} damaged tiles deduced; {unresolved} remain unknown."
    )
    print("Partially repaired board:")
    for row in range(height):
        start = row * width
        print("".join(repaired[start:start + width]))
    print(f"Estimated print time: {total_time} microseconds")


if __name__ == "__main__":
    main()
