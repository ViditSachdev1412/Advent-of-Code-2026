from fractions import Fraction
from pathlib import Path
import re

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day7.md"
lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]

anchor_pattern = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
offset_pattern = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
midpoint_pattern = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

positions: dict[str, tuple[Fraction, Fraction]] = {}
offsets = []
midpoints = []

for line in lines:
    if match := anchor_pattern.fullmatch(line):
        name, x, y = match.groups()
        point = (Fraction(int(x)), Fraction(int(y)))
        if name in positions and positions[name] != point:
            raise ValueError(f"Conflicting fixed coordinates for {name}")
        positions[name] = point
    elif match := offset_pattern.fullmatch(line):
        name, dx, dy, reference = match.groups()
        offsets.append((name, reference, (int(dx), int(dy))))
    elif match := midpoint_pattern.fullmatch(line):
        name, first, second = match.groups()
        midpoints.append((name, first, second))
    else:
        raise ValueError(f"Could not parse instruction: {line}")


def assign(name: str, point: tuple[Fraction, Fraction]) -> bool:
    if name in positions:
        if positions[name] != point:
            raise ValueError(f"Conflicting constraints for {name}")
        return False
    positions[name] = point
    return True


changed = True
while changed:
    changed = False

    for name, reference, (dx, dy) in offsets:
        if reference in positions:
            ref_x, ref_y = positions[reference]
            changed |= assign(name, (ref_x + dx, ref_y + dy))
        if name in positions:
            x, y = positions[name]
            changed |= assign(reference, (x - dx, y - dy))

    for name, first, second in midpoints:
        if name in positions and first in positions:
            x, y = positions[name]
            first_x, first_y = positions[first]
            changed |= assign(second, (2 * x - first_x, 2 * y - first_y))
        elif name in positions and second in positions:
            x, y = positions[name]
            second_x, second_y = positions[second]
            changed |= assign(first, (2 * x - second_x, 2 * y - second_y))
        elif first in positions and second in positions:
            first_x, first_y = positions[first]
            second_x, second_y = positions[second]
            changed |= assign(
                name,
                ((first_x + second_x) / 2, (first_y + second_y) / 2),
            )

if "SHOVEL" not in positions:
    raise ValueError("Could not resolve the SHOVEL coordinates")

x, y = positions["SHOVEL"]
if x.denominator != 1 or y.denominator != 1:
    print(f"{x},{y}")
else:
    print(f"{x.numerator},{y.numerator}")
