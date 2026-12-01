from collections import Counter
import re
from functools import reduce
from operator import mul

# Read and parse the file
with open("../inputs-2026/input1_day1.md", "r") as file:
    content = file.read()

numbers = list(map(int, re.findall(r'-?\d+', content)))

top_3 = Counter(numbers).most_common(3)

result = reduce(mul, (num for num, count in top_3), 1)

print("Top 3:", top_3)
print("Final product:", result)