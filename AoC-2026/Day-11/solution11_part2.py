from pathlib import Path
import re

INPUT_PATH = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input-day11.md"
ADD_PATTERN = re.compile(r"^acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$")
SUBTRACT_PATTERN = re.compile(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$")

# An interval is inclusive. None means negative infinity for its lower bound
# and positive infinity for its upper bound.
Interval = tuple[int | None, int | None]


def intersect_at_most(interval: Interval, limit: int) -> Interval | None:
    low, high = interval
    new_high = limit if high is None else min(high, limit)
    if low is not None and low > new_high:
        return None
    return low, new_high


def intersect_at_least(interval: Interval, limit: int) -> Interval | None:
    low, high = interval
    new_low = limit if low is None else max(low, limit)
    if high is not None and new_low > high:
        return None
    return new_low, high


def merge_intervals(intervals: list[Interval]) -> list[Interval]:
    if not intervals:
        return []
    intervals.sort(key=lambda interval: float("-inf") if interval[0] is None else interval[0])
    merged = [intervals[0]]

    for low, high in intervals[1:]:
        previous_low, previous_high = merged[-1]
        if previous_high is None or low is None or low <= previous_high + 1:
            new_high = (
                None
                if previous_high is None or high is None
                else max(previous_high, high)
            )
            merged[-1] = (previous_low, new_high)
        else:
            merged.append((low, high))

    return merged


def inverse_instruction(
    intervals: list[Interval],
    operation: str,
    operand: int,
    comparison: str | None,
    threshold: int | None,
) -> list[Interval]:
    result = []

    for low, high in intervals:
        if operation == "add":
            # y = x + operand  =>  x = y - operand
            inverse = (
                None if low is None else low - operand,
                None if high is None else high - operand,
            )
        else:
            # y = operand - x  =>  x = operand - y
            inverse = (
                None if high is None else operand - high,
                None if low is None else operand - low,
            )

        if comparison is None:
            result.append(inverse)
            continue

        assert threshold is not None
        if comparison == "<":
            # Executed for x <= threshold-1; skipped for x >= threshold.
            executed = intersect_at_most(inverse, threshold - 1)
            skipped = intersect_at_least((low, high), threshold)
        else:
            # Executed for x >= threshold+1; skipped for x <= threshold.
            executed = intersect_at_least(inverse, threshold + 1)
            skipped = intersect_at_most((low, high), threshold)

        if executed is not None:
            result.append(executed)
        if skipped is not None:
            result.append(skipped)

    return merge_intervals(result)


def main() -> None:
    instructions = []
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

        instructions.append((
            operation,
            int(operand),
            comparison,
            int(threshold) if threshold is not None else None,
        ))

    possible = [(2026, 2026)]
    for operation, operand, comparison, threshold in reversed(instructions):
        possible = inverse_instruction(
            possible, operation, operand, comparison, threshold
        )
        if not possible:
            break

    if any(low is None or high is None for low, high in possible):
        raise ValueError("The set of matching location IDs is unbounded")

    count = sum(high - low + 1 for low, high in possible)
    print(count)


if __name__ == "__main__":
    main()
