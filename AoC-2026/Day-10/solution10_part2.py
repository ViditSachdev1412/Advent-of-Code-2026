from array import array
from collections import deque
from heapq import heappop, heappush
from itertools import combinations, count, product
from math import prod
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day10.md"
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))  # U, R, D, L
MAX_DIRECT_STATES = 3_000_000


def build_agents(rows: list[str]) -> list[dict]:
    height, width = len(rows), len(rows[0])
    unseen = {
        (row, col)
        for row in range(height)
        for col in range(width)
        if rows[row][col] != "#"
    }
    agents = []

    while unseen:
        start = min(unseen)
        unseen.remove(start)
        cells = [start]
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

            for dr, dc in DIRECTIONS:
                neighbor = (row + dr, col + dc)
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    cells.append(neighbor)
                    queue.append(neighbor)

        if not robots and not shelters:
            continue
        if len(robots) != 1 or len(shelters) != 1:
            raise ValueError(
                "Expected each occupied component to contain exactly one robot "
                "and one shelter"
            )

        cell_index = {cell: index for index, cell in enumerate(cells)}
        transitions = []
        for row, col in cells:
            next_positions = []
            for dr, dc in DIRECTIONS:
                next_positions.append(cell_index.get((row + dr, col + dc), cell_index[(row, col)]))
            transitions.append(tuple(next_positions))

        predecessors = []
        for direction in range(4):
            by_target = [[] for _ in cells]
            for source, next_positions in enumerate(transitions):
                by_target[next_positions[direction]].append(source)
            predecessors.append(by_target)

        agents.append({
            "transitions": transitions,
            "predecessors": predecessors,
            "start": cell_index[robots[0]],
            "goal": cell_index[shelters[0]],
            "size": len(cells),
        })

    if not agents:
        raise ValueError("No robots were found")
    return agents


def direct_product_bfs(agents: list[dict]) -> int:
    sizes = [agent["size"] for agent in agents]
    strides = [1] * len(agents)
    for index in range(len(agents) - 2, -1, -1):
        strides[index] = strides[index + 1] * sizes[index + 1]

    start = sum(agent["start"] * stride for agent, stride in zip(agents, strides))
    goal = sum(agent["goal"] * stride for agent, stride in zip(agents, strides))
    state_count = prod(sizes)
    distances = array("i", [-1]) * state_count
    distances[start] = 0
    queue = array("i", [start])
    head = 0

    while head < len(queue):
        state = queue[head]
        head += 1
        distance = distances[state]
        if state == goal:
            return distance

        positions = [
            (state // stride) % size
            for stride, size in zip(strides, sizes)
        ]
        for direction in range(4):
            next_state = sum(
                agent["transitions"][position][direction] * stride
                for agent, position, stride in zip(agents, positions, strides)
            )
            if distances[next_state] == -1:
                distances[next_state] = distance + 1
                queue.append(next_state)

        if head % 500_000 == 0:
            print(f"  BFS explored {head:,} joint states...")

    raise ValueError("No broadcast instruction sequence reaches all shelters")


def build_pattern_table(agents: list[dict], subset: tuple[int, ...]):
    sizes = [agents[index]["size"] for index in subset]
    strides = [1] * len(subset)
    for index in range(len(subset) - 2, -1, -1):
        strides[index] = strides[index + 1] * sizes[index + 1]

    state_count = prod(sizes)
    goal_state = sum(
        agents[index]["goal"] * stride
        for index, stride in zip(subset, strides)
    )
    distances = array("i", [-1]) * state_count
    distances[goal_state] = 0
    queue = array("i", [goal_state])
    head = 0

    while head < len(queue):
        state = queue[head]
        head += 1
        next_distance = distances[state] + 1
        positions = [
            (state // stride) % size
            for stride, size in zip(strides, sizes)
        ]

        for direction in range(4):
            predecessor_lists = [
                agents[index]["predecessors"][direction][position]
                for index, position in zip(subset, positions)
            ]
            for previous_positions in product(*predecessor_lists):
                previous_state = sum(
                    position * stride
                    for position, stride in zip(previous_positions, strides)
                )
                if distances[previous_state] == -1:
                    distances[previous_state] = next_distance
                    queue.append(previous_state)

    return subset, strides, distances


def pattern_database_astar(agents: list[dict]) -> int:
    agent_count = len(agents)
    pattern_size = min(3, agent_count)
    subsets = list(combinations(range(agent_count), pattern_size))
    patterns = []

    print(f"  Building {len(subsets)} exact {pattern_size}-robot pattern tables...")
    for number, subset in enumerate(subsets, start=1):
        patterns.append(build_pattern_table(agents, subset))
        if number % 25 == 0 or number == len(subsets):
            print(f"    Built {number}/{len(subsets)} pattern tables")

    start = tuple(agent["start"] for agent in agents)
    goal = tuple(agent["goal"] for agent in agents)

    def heuristic(state: tuple[int, ...]) -> int | None:
        lower_bound = 0
        for subset, strides, distances in patterns:
            pattern_state = sum(
                state[index] * stride
                for index, stride in zip(subset, strides)
            )
            distance = distances[pattern_state]
            if distance < 0:
                return None
            lower_bound = max(lower_bound, distance)
        return lower_bound

    initial_h = heuristic(start)
    if initial_h is None:
        raise ValueError("Some robots cannot reach their shelters under a shared sequence")

    best_cost = {start: 0}
    serial = count()
    frontier = [(initial_h, 0, next(serial), start)]
    expanded = 0

    while frontier:
        _, negative_cost, _, state = heappop(frontier)
        cost = -negative_cost
        if best_cost.get(state) != cost:
            continue
        if state == goal:
            return cost

        expanded += 1
        if expanded % 100_000 == 0:
            print(f"  A* explored {expanded:,} joint states...")

        for direction in range(4):
            next_state = tuple(
                agent["transitions"][position][direction]
                for agent, position in zip(agents, state)
            )
            if next_state == state:
                continue

            next_cost = cost + 1
            if next_cost >= best_cost.get(next_state, 1 << 60):
                continue
            remaining = heuristic(next_state)
            if remaining is None:
                continue

            best_cost[next_state] = next_cost
            heappush(
                frontier,
                (next_cost + remaining, -next_cost, next(serial), next_state),
            )

    raise ValueError("No broadcast instruction sequence reaches all shelters")


def solve_region(rows: list[str]) -> int:
    agents = build_agents(rows)
    state_count = prod(agent["size"] for agent in agents)
    print(
        f"  {len(agents)} robots; component sizes "
        f"{[agent['size'] for agent in agents]}"
    )
    if state_count <= MAX_DIRECT_STATES:
        return direct_product_bfs(agents)
    return pattern_database_astar(agents)


def main() -> None:
    regions = [
        block.splitlines()
        for block in INPUT_PATH.read_text().strip().split("\n\n")
        if block.strip()
    ]

    answers = []
    for index, rows in enumerate(regions, start=1):
        if not rows or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError(f"Region {index} is not a rectangular grid")
        print(f"Region {index}:")
        answer = solve_region(rows)
        answers.append(answer)
        print(f"  Minimum broadcast instructions: {answer}")

    print(f"Product: {prod(answers)}")


if __name__ == "__main__":
    main()
