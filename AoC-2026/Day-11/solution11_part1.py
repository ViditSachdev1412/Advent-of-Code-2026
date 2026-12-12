from pathlib import Path
import re

INPUT_PATH = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input-day11.md"
ADD_PATTERN = re.compile(r"^acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$")
SUBTRACT_PATTERN = re.compile(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$")

accumulator = 2026

for line_number, raw_line in enumerate(INPUT_PATH.read_text().splitlines(), start=1):
    line = raw_line.strip()
    if not line:
        continue

    match = ADD_PATTERN.fullmatch(line)
    if match:
        operand, comparison, threshold = match.groups()
        operation = "add"
    else:
        match = SUBTRACT_PATTERN.fullmatch(line)
        if not match:
            raise ValueError(f"Could not parse instruction on line {line_number}: {line}")
        operand, comparison, threshold = match.groups()
        operation = "subtract"

    should_execute = True
    if comparison == "<":
        should_execute = accumulator < int(threshold)
    elif comparison == ">":
        should_execute = accumulator > int(threshold)

    if should_execute:
        value = int(operand)
        if operation == "add":
            accumulator += value
        else:
            accumulator = value - accumulator

print(accumulator)
