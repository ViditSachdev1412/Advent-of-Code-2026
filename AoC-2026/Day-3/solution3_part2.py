from pathlib import Path

input_path = Path("../Inputs-2026/input_day3.md")
grid = [
    line.strip()
    for line in input_path.read_text().splitlines()
    if line.strip()
]

trees = {
    (r, c)
    for r, row in enumerate(grid)
    for c, cell in enumerate(row)
    if cell == "#"
}

# Treat each pair of trees as a possible square side. Rotating that side
# by 90 degrees gives the other two corners. Each square has four sides,
# so divide the number of successful constructions by four.
points = list(trees)
constructed_squares = 0

for i, (r1, c1) in enumerate(points):
    for r2, c2 in points[i + 1:]:
        dr = r2 - r1
        dc = c2 - c1

        for direction in (1, -1):
            perpendicular_r = direction * -dc
            perpendicular_c = direction * dr

            if (
                (r1 + perpendicular_r, c1 + perpendicular_c) in trees
                and (r2 + perpendicular_r, c2 + perpendicular_c) in trees
            ):
                constructed_squares += 1

print(constructed_squares // 4)
