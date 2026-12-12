from math import isqrt
from pathlib import Path

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day4.md"
barcode = "".join(input_path.read_text().split())
known_positions = [
    (index, color)
    for index, color in enumerate(barcode)
    if color != "?"
]


def divisors(number: int):
    for divisor in range(1, isqrt(number) + 1):
        if number % divisor == 0:
            yield divisor
            other = number // divisor
            if other != divisor:
                yield other


def minimum_instruction_count(text: str, known: list[tuple[int, str]]) -> int:
    """Find the shortest period whose repeated colors match all known positions."""
    forbidden = bytearray(len(text) + 1)

    for period in range(1, len(text) + 1):
        if forbidden[period]:
            continue

        first_by_slot = [None] * period
        conflict = None

        for index, color in known:
            slot = index % period
            first = first_by_slot[slot]
            if first is None:
                first_by_slot[slot] = (index, color)
            elif first[1] != color:
                conflict = (first[0], index)
                break

        if conflict is None:
            return period

        # This conflicting pair also rules out every divisor of its distance.
        distance = conflict[1] - conflict[0]
        for divisor in divisors(distance):
            forbidden[divisor] = 1

    raise ValueError("No valid instruction sequence found")


print(minimum_instruction_count(barcode, known_positions))
