from pathlib import Path
import re

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day5.md"
buttons = re.findall(r"\[([^\]]+)\]", input_path.read_text())


def press(value: int, button: str) -> int:
    if button == "oct":
        return int(oct(value)[2:])
    if button == "bksp":
        return value // 10
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        source, replacement = button.split("->")
        return int(str(value).replace(source, replacement))

    # A plain number button appends its digits; from zero it replaces the 0.
    displayed = str(value)
    return int(("" if value == 0 else displayed) + button)


reachable = {0}
frontier = {0}
for _ in range(3):
    frontier = {
        press(value, button)
        for value in frontier
        for button in buttons
    }
    reachable.update(frontier)

print(sum(reachable))
