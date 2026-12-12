from pathlib import Path

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day8.md"
parameters = {}
for line in input_path.read_text().splitlines():
    if line.strip():
        key, value = line.split(":", 1)
        parameters[key.strip()] = value.strip()

seed = parameters["Seed"]
password_start = int(parameters["Password start"])
password_length = int(parameters["Password length"])

extended = seed
step = 1
required_length = password_start - 1 + password_length

while len(extended) < required_length:
    start_index = step - 1  # The step number is one-based in the instructions.
    copied = extended[start_index:start_index + step]
    extended += copied[::-1]
    step += 1

password = extended[password_start - 1:required_length]
print(password)
