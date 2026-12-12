from fractions import Fraction
from pathlib import Path
import re

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day7.md"
lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]

anchor_pattern = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
offset_pattern = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
midpoint_pattern = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

# Each equation is (sparse coefficients, x right-hand side, y right-hand side).
equations = []
parent: dict[str, str] = {}


def find(name: str) -> str:
    parent.setdefault(name, name)
    if parent[name] != name:
        parent[name] = find(parent[name])
    return parent[name]


def union(first: str, second: str) -> None:
    first_root = find(first)
    second_root = find(second)
    if first_root != second_root:
        parent[first_root] = second_root


def add_coefficient(coefficients: dict[str, int], name: str, value: int) -> None:
    coefficients[name] = coefficients.get(name, 0) + value
    if coefficients[name] == 0:
        del coefficients[name]


for line in lines:
    if match := anchor_pattern.fullmatch(line):
        name, x, y = match.groups()
        coefficients = {name: 1}
        find(name)
        equations.append((coefficients, int(x), int(y)))
    elif match := offset_pattern.fullmatch(line):
        name, dx, dy, reference = match.groups()
        coefficients: dict[str, int] = {}
        add_coefficient(coefficients, name, 1)
        add_coefficient(coefficients, reference, -1)
        union(name, reference)
        equations.append((coefficients, int(dx), int(dy)))
    elif match := midpoint_pattern.fullmatch(line):
        name, first, second = match.groups()
        coefficients = {}
        add_coefficient(coefficients, name, 2)
        add_coefficient(coefficients, first, -1)
        add_coefficient(coefficients, second, -1)
        union(name, first)
        union(name, second)
        equations.append((coefficients, 0, 0))
    else:
        raise ValueError(f"Could not parse instruction: {line}")

if "X" not in parent:
    raise ValueError("No instructions mention location X")

# Only solve the connected constraint component containing X.
target_root = find("X")
component = sorted(name for name in parent if find(name) == target_root)
column = {name: index for index, name in enumerate(component)}
component_equations = [
    (coefficients, x, y)
    for coefficients, x, y in equations
    if all(name in column for name in coefficients)
]


def solve_coordinate(rhs_index: int) -> Fraction:
    """Sparse exact Gaussian elimination, followed by target back-substitution."""
    pivots: dict[int, tuple[dict[int, Fraction], Fraction]] = {}

    for coefficients, x_rhs, y_rhs in component_equations:
        row = {
            column[name]: Fraction(coefficient)
            for name, coefficient in coefficients.items()
        }
        rhs = Fraction((x_rhs, y_rhs)[rhs_index])

        while row:
            pivot = min(row)
            factor = row[pivot]

            if pivot in pivots:
                pivot_row, pivot_rhs = pivots[pivot]
                for index, coefficient in pivot_row.items():
                    value = row.get(index, Fraction(0)) - factor * coefficient
                    if value:
                        row[index] = value
                    else:
                        row.pop(index, None)
                rhs -= factor * pivot_rhs
            else:
                row = {index: value / factor for index, value in row.items()}
                pivots[pivot] = (row, rhs / factor)
                break

        if not row and rhs:
            raise ValueError("The location instructions are inconsistent")

    # Free variables are set symbolically; this verifies whether X is uniquely
    # determined even if unrelated locations in this component are not.
    expressions: dict[int, tuple[Fraction, dict[int, Fraction]]] = {
        index: (Fraction(0), {index: Fraction(1)})
        for index in range(len(component))
        if index not in pivots
    }

    for pivot in sorted(pivots, reverse=True):
        row, rhs = pivots[pivot]
        constant = rhs
        free_terms: dict[int, Fraction] = {}

        for index, coefficient in row.items():
            if index == pivot:
                continue
            other_constant, other_terms = expressions[index]
            constant -= coefficient * other_constant
            for free_index, free_coefficient in other_terms.items():
                value = free_terms.get(free_index, Fraction(0)) - coefficient * free_coefficient
                if value:
                    free_terms[free_index] = value
                else:
                    free_terms.pop(free_index, None)

        expressions[pivot] = (constant, free_terms)

    target_index = column["X"]
    if target_index not in expressions:
        raise ValueError("Could not determine the coordinate of X")
    value, free_terms = expressions[target_index]
    if free_terms:
        raise ValueError("The instructions do not uniquely determine X")
    return value


def format_coordinate(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else str(value)


x = solve_coordinate(0)
y = solve_coordinate(1)
print(f"{format_coordinate(x)},{format_coordinate(y)}")
