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

count = 0

for r, row in enumerate(grid):
    tree_columns = [c for c, cell in enumerate(row) if cell == "#"]

    for i, c1 in enumerate(tree_columns):
        for c2 in tree_columns[i + 1:]:
            side = c2 - c1
            bottom_r = r + side

            if bottom_r < len(grid) and (
                (bottom_r, c1) in trees
                and (bottom_r, c2) in trees
            ):
                count += 1

print(count)
