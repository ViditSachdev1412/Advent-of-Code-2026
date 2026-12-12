from collections import deque
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day9.md"
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))  # N, E, S, W
OPPOSITE = (2, 3, 0, 1)
SHAPES = ("|", "-", "F", "7", "L", "J", "#")
SHAPE_ID = {shape: index for index, shape in enumerate(SHAPES)}
PIPE_COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

# Each mask lists the directions in which that tile connects.
PORTS = (
    (1 << 0) | (1 << 2),  # | : north, south
    (1 << 1) | (1 << 3),  # - : east, west
    (1 << 1) | (1 << 2),  # F : east, south
    (1 << 2) | (1 << 3),  # 7 : south, west
    (1 << 0) | (1 << 1),  # L : north, east
    (1 << 0) | (1 << 3),  # J : north, west
    0,                    # # : obstruction
)


def build_tables():
    support = [[0] * 128 for _ in range(4)]
    port_any = [[False] * 128 for _ in range(4)]
    port_all = [[False] * 128 for _ in range(4)]

    for direction in range(4):
        for domain in range(1, 128):
            members = [shape for shape in range(7) if domain & (1 << shape)]
            port_any[direction][domain] = any(
                PORTS[shape] & (1 << direction) for shape in members
            )
            port_all[direction][domain] = all(
                PORTS[shape] & (1 << direction) for shape in members
            )

            supported_shapes = 0
            for shape in range(7):
                connects = bool(PORTS[shape] & (1 << direction))
                if any(
                    connects == bool(PORTS[neighbor_shape] & (1 << OPPOSITE[direction]))
                    for neighbor_shape in members
                ):
                    supported_shapes |= 1 << shape
            support[direction][domain] = supported_shapes

    no_port = [
        sum(1 << shape for shape in range(7) if not PORTS[shape] & (1 << direction))
        for direction in range(4)
    ]
    return support, port_any, port_all, no_port


SUPPORT, PORT_ANY, PORT_ALL, NO_PORT = build_tables()
ALL_DAMAGED_SHAPES = (1 << 6) - 1


def main() -> None:
    rows = [line.strip() for line in INPUT_PATH.read_text().splitlines() if line.strip()]
    if not rows or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("The input must be a non-empty rectangular board")

    height, width = len(rows), len(rows[0])
    original = "".join(rows)
    cell_count = height * width
    domains = [0] * cell_count

    for cell, tile in enumerate(original):
        if tile == ".":
            domains[cell] = ALL_DAMAGED_SHAPES
        elif tile in SHAPE_ID:
            domains[cell] = 1 << SHAPE_ID[tile]
        else:
            raise ValueError(f"Unexpected board tile: {tile!r}")

    neighbors = [[-1] * 4 for _ in range(cell_count)]
    for row in range(height):
        for col in range(width):
            cell = row * width + col
            for direction, (dr, dc) in enumerate(DIRECTIONS):
                nr, nc = row + dr, col + dc
                if 0 <= nr < height and 0 <= nc < width:
                    neighbors[cell][direction] = nr * width + nc
                else:
                    domains[cell] &= NO_PORT[direction]

    if any(domain == 0 for domain in domains):
        raise ValueError("A fixed pipe points off the board")

    trace_count = sum(tile != "#" for tile in original)
    trail: list[tuple[int, int]] = []
    search_nodes = 0

    def rollback(checkpoint: int) -> None:
        while len(trail) > checkpoint:
            cell, old_domain = trail.pop()
            domains[cell] = old_domain

    def propagate(queue: deque[tuple[int, int]]) -> bool:
        while queue:
            cell, direction = queue.popleft()
            neighbor = neighbors[cell][direction]
            supported = domains[cell] & SUPPORT[direction][domains[neighbor]]
            if supported == domains[cell]:
                continue
            if supported == 0:
                return False

            trail.append((cell, domains[cell]))
            domains[cell] = supported

            # Recheck each other neighbor against the narrowed domain.
            for direction_from_cell, other in enumerate(neighbors[cell]):
                if other != -1 and other != neighbor:
                    queue.append((other, OPPOSITE[direction_from_cell]))
        return True

    def globally_feasible() -> bool:
        forced_degree = [0] * cell_count
        possible_degree = [0] * cell_count
        parent = list(range(cell_count))
        component_size = [1] * cell_count

        def find(cell: int) -> int:
            while parent[cell] != cell:
                parent[cell] = parent[parent[cell]]
                cell = parent[cell]
            return cell

        for cell, tile in enumerate(original):
            if tile == "#":
                continue
            for direction, neighbor in enumerate(neighbors[cell]):
                if neighbor <= cell or original[neighbor] == "#":
                    continue
                other_direction = OPPOSITE[direction]
                can_connect = (
                    PORT_ANY[direction][domains[cell]]
                    and PORT_ANY[other_direction][domains[neighbor]]
                )
                if can_connect:
                    possible_degree[cell] += 1
                    possible_degree[neighbor] += 1

                must_connect_here = PORT_ALL[direction][domains[cell]]
                must_connect_there = PORT_ALL[other_direction][domains[neighbor]]
                if must_connect_here != must_connect_there:
                    return False
                if must_connect_here:
                    forced_degree[cell] += 1
                    forced_degree[neighbor] += 1
                    if forced_degree[cell] > 2 or forced_degree[neighbor] > 2:
                        return False

                    root_a, root_b = find(cell), find(neighbor)
                    if root_a == root_b:
                        # A forced smaller loop can never join the remaining traces.
                        if component_size[root_a] < trace_count:
                            return False
                    else:
                        if component_size[root_a] < component_size[root_b]:
                            root_a, root_b = root_b, root_a
                        parent[root_b] = root_a
                        component_size[root_a] += component_size[root_b]

        for cell, tile in enumerate(original):
            if tile != "#" and (
                forced_degree[cell] > 2 or possible_degree[cell] < 2
            ):
                return False

        # Every trace must still be reachable from every other through edges
        # that remain possible in the current domains.
        start = next((cell for cell, tile in enumerate(original) if tile != "#"), None)
        if start is None:
            return False
        visited = bytearray(cell_count)
        visited[start] = 1
        queue = [start]
        for cell in queue:
            for direction, neighbor in enumerate(neighbors[cell]):
                if neighbor == -1 or original[neighbor] == "#" or visited[neighbor]:
                    continue
                if (
                    PORT_ANY[direction][domains[cell]]
                    and PORT_ANY[OPPOSITE[direction]][domains[neighbor]]
                ):
                    visited[neighbor] = 1
                    queue.append(neighbor)
        return len(queue) == trace_count

    def choose_cell() -> int | None:
        best_cell = None
        best_key = None
        for cell, tile in enumerate(original):
            if tile == "#" or domains[cell].bit_count() <= 1:
                continue
            neighbor_pressure = sum(
                domains[neighbor].bit_count()
                for neighbor in neighbors[cell]
                if neighbor != -1
            )
            key = (domains[cell].bit_count(), neighbor_pressure)
            if best_key is None or key < best_key:
                best_cell, best_key = cell, key
        return best_cell

    def search() -> bool:
        nonlocal search_nodes
        search_nodes += 1
        if search_nodes % 1000 == 0:
            print(f"  Search nodes explored: {search_nodes}")

        if not globally_feasible():
            return False

        cell = choose_cell()
        if cell is None:
            return True

        choices = domains[cell]
        while choices:
            bit = choices & -choices
            choices -= bit
            checkpoint = len(trail)
            trail.append((cell, domains[cell]))
            domains[cell] = bit
            queue = deque(
                (neighbor, OPPOSITE[direction])
                for direction, neighbor in enumerate(neighbors[cell])
                if neighbor != -1
            )

            if propagate(queue) and search():
                return True
            rollback(checkpoint)
        return False

    initial_queue = deque(
        (cell, direction)
        for cell in range(cell_count)
        for direction in range(4)
        if neighbors[cell][direction] != -1
    )
    print(f"Loaded {height}x{width} board; propagating known pipe constraints...")
    if not propagate(initial_queue):
        raise ValueError("The fixed pipe clues are inconsistent")

    initially_deduced = sum(
        original[cell] == "." and domain.bit_count() == 1
        for cell, domain in enumerate(domains)
    )
    print(f"Initial propagation fixed {initially_deduced} damaged tiles; searching for one loop...")
    trail.clear()

    if not search():
        raise ValueError("No single-loop repair satisfies the input constraints")

    repaired = [
        SHAPES[domain.bit_length() - 1]
        for domain in domains
    ]
    total_time = 0
    for cell, tile in enumerate(repaired):
        if tile in PIPE_COST:
            row, col = divmod(cell, width)
            total_time += PIPE_COST[tile] * (1 + row + 1000 * col)

    print(f"Single loop found after {search_nodes} search nodes.")
    print("Fully repaired board:")
    for row in range(height):
        start = row * width
        print("".join(repaired[start:start + width]))
    print(f"Estimated print time: {total_time} microseconds")


if __name__ == "__main__":
    main()
