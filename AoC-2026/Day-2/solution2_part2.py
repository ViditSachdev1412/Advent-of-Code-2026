from collections import Counter
from pathlib import Path

COLORS = "roygbv"

def rearranged_distance(program: str) -> int:
    remaining = Counter(program.strip())
    position = 0  # red
    total = 0

    while sum(remaining.values()) > 0:
        # From the current color, try distance 6, then 5, down to 1.
        for distance in range(6, 0, -1):
            target = (position + distance) % 6
            color = COLORS[target]

            if remaining[color]:
                remaining[color] -= 1
                total += distance
                position = target
                break

    return total


program = Path("../Inputs-2026/input_day2.md").read_text()
print(rearranged_distance(program))