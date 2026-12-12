"""Exact recursive shortest-path solver for AoC 2026 Day 12."""
from collections import defaultdict, deque
import heapq
import math
from pathlib import Path

INPUT = Path(r"C:\Users\vidyut\Desktop\AoC-2026\Inputs-2026\input_day12.md")
MOVES = (-1j, 1, 1j, -1)  # north, east, south, west


def read_rooms():
    blocks = [b.strip() for b in INPUT.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    rooms = {}
    for i in range(0, len(blocks), 3):
        header, recursive, mundane = blocks[i : i + 3]
        name = header.split('"')[1]
        layout = {}
        floor = set()
        for r, (names, cells) in enumerate(zip(recursive.splitlines(), mundane.splitlines())):
            for c, (ch, cell) in enumerate(zip(names, cells)):
                layout[c + r * 1j] = ch
                if cell == ".":
                    floor.add(c + r * 1j)
        rooms[name] = (layout, floor)
    return rooms


def solve(expansions=8):
    data = read_rooms()
    size = math.isqrt(len(data["T"][0]))
    half = size // 2
    doors = [half * (1 + 1j) + half * move for move in MOVES]

    # Base summaries: shortest paths inside each mundane room between doors.
    tables = defaultdict(list)
    for name, (_, floor) in data.items():
        for door in doors:
            distances = {door: 0}
            queue = deque([door])
            while queue:
                pos = queue.popleft()
                for move in MOVES:
                    nxt = pos + move
                    if nxt in floor and nxt not in distances:
                        distances[nxt] = distances[pos] + 1
                        queue.append(nxt)
            tables[name].append([distances.get(other, math.inf) for other in doors])

    # Each pass summarizes one recursive-template layer. The initial T template
    # is already recursive, so 8 requested expansions require 9 compositions.
    sources_by_side = [[(door, side)] for side, door in enumerate(doors)]
    sources_by_side.append([(r * 1j, 3) for r in range(size)])

    for _ in range(expansions + 1):
        expanded = defaultdict(list)
        crossings = {}
        for name, (layout, _) in data.items():
            for sources in sources_by_side:
                best = {}
                heap = [(0, pos.imag, pos.real, side) for pos, side in sources]
                while heap:
                    dist, r, c, side = heapq.heappop(heap)
                    pos = c + r * 1j
                    state = (pos, side)
                    if state in best:
                        continue
                    best[state] = dist

                    for other, step in enumerate(tables[layout[pos]][side]):
                        if step < math.inf:
                            heapq.heappush(heap, (dist + step, r, c, other))

                    nxt = pos + MOVES[side]
                    if nxt in layout:
                        heapq.heappush(heap, (dist + 1, nxt.imag, nxt.real, (side + 2) % 4))

                expanded[name].append([best.get((door, side), math.inf)
                                       for door, side in zip(doors, range(4))])
                if len(sources) == size:
                    crossings[name] = min(
                        best.get((size - 1 + r * 1j, 1), math.inf) for r in range(size)
                    )
        tables = expanded

    return crossings["T"]


if __name__ == "__main__":
    print(solve(8))
