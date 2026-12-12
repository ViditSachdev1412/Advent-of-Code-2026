from collections import deque
from pathlib import Path
import re

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day5.md"
buttons = re.findall(r"\[([^\]]+)\]", input_path.read_text())
MAX_VALUE = 9999


def press(value: int, button: str) -> int:
    if button == "oct":
        result = int(oct(value)[2:])
    elif button == "bksp":
        result = value // 10
    elif button.startswith("*"):
        result = value * int(button[1:])
    elif button.startswith("/"):
        result = value // int(button[1:])
    elif "->" in button:
        source, replacement = button.split("->")
        result = int(str(value).replace(source, replacement))
    else:
        displayed = str(value)
        result = int(("" if value == 0 else displayed) + button)

    # An over-limit operation is ignored by the microwave.
    return result if result <= MAX_VALUE else value


reachable = {0}
queue = deque([0])

while queue:
    value = queue.popleft()
    for button in buttons:
        result = press(value, button)
        if result not in reachable:
            reachable.add(result)
            queue.append(result)

print(sum(reachable))
