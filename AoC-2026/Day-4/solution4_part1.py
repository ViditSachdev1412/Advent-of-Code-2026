from pathlib import Path

input_path = Path(__file__).resolve().parent.parent / "Inputs-2026" / "input_day4.md"
barcodes = [
    line.strip()
    for line in input_path.read_text().splitlines()
    if line.strip()
]


def minimum_instruction_count(barcode: str) -> int:
    """Find the shortest repeating pattern consistent with known colors."""
    for period in range(1, len(barcode) + 1):
        pattern = [None] * period
        valid = True

        for index, color in enumerate(barcode):
            if color == "?":
                continue

            slot = index % period
            if pattern[slot] is None:
                pattern[slot] = color
            elif pattern[slot] != color:
                valid = False
                break

        if valid:
            return period

    raise ValueError(f"No valid instruction sequence for barcode: {barcode}")


total = sum(minimum_instruction_count(barcode) for barcode in barcodes)
print(total)
