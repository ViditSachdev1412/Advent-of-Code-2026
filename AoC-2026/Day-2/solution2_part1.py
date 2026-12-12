from pathlib import Path

def distance_traveled(program: str) -> int:
    colors = "roygbv"
    position = 0  # starts at red
    total = 0

    for instruction in program.strip():
        target = colors.index(instruction)
        steps = (target - position) % len(colors)
        total += steps or len(colors)
        position = target

    return total


program = Path("../Inputs-2026/input_day2.md").read_text().strip()
print(distance_traveled(program))