from math import isqrt
from pathlib import Path

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day8.md"
parameters = {}
for line in input_path.read_text().splitlines():
    if line.strip():
        key, value = line.split(":", 1)
        parameters[key.strip()] = value.strip()

seed = parameters["Seed"]
password_start = int(parameters["Password start"]) + 100_000_000_000_000
password_length = int(parameters["Password length"])


def character_at(index: int) -> str:
    """Find a zero-based character without constructing the enormous string."""
    while index >= len(seed):
        offset_from_seed = index - len(seed)

        # Step n appends n letters, so the added length through step n is T_n.
        # Find the first step whose appended block contains this index.
        completed_steps = (isqrt(8 * offset_from_seed + 1) - 1) // 2
        step = completed_steps + 1
        previous_length = len(seed) + (step - 1) * step // 2
        offset_in_block = index - previous_length

        # The block is the reverse of old indices step-1 through 2*step-2.
        index = 2 * step - 2 - offset_in_block

    return seed[index]


password = "".join(
    character_at(password_start - 1 + offset)
    for offset in range(password_length)
)
print(password)
