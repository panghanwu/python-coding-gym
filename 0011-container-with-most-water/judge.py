"""Judge for 11. Container With Most Water.

Inside this folder:

    python judge.py            # grade answer() in draft.py
    python judge.py other.py   # grade answer() in another file
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # make the shared harness importable
from harness import Case, run  # noqa: E402

# Constraints from PROBLEM.md
MAX_LEN = 10**5  # 2 <= len(height) <= MAX_LEN
MAX_HEIGHT = 10**4  # 0 <= height[i] <= MAX_HEIGHT

cases = [
    # Examples from PROBLEM.md
    Case(inputs={'height': [2, 6, 3, 5, 1, 4]}, expected=16, note='example 1'),
    Case(inputs={'height': [9, 2]}, expected=2, note='example 2, two lines'),
    Case(inputs={'height': [0, 7, 0]}, expected=0, note='example 3, no water at all'),
    # Small edge cases
    Case(inputs={'height': [0, 0]}, expected=0, note='two zero lines'),
    Case(inputs={'height': [3, 3]}, expected=3, note='two equal lines'),
    Case(inputs={'height': [1, 5, 5, 1]}, expected=5, note='the inner pair beats the widest (1 * 3)'),
    Case(inputs={'height': [3, 1, 1, 1, 1, 10, 10]}, expected=18,
         note='a short far line (3 * 6) beats the two tallest (10 * 1)'),
    Case(inputs={'height': [1, 2, 3, 4, 5]}, expected=6, note='increasing, (i + 1) * (4 - i) peaks at 6'),
    Case(inputs={'height': [5, 4, 3, 2, 1]}, expected=6, note='decreasing, the mirror image'),
    Case(inputs={'height': [4, 1, 2, 1, 4]}, expected=16, note='equal lines at both ends'),
    Case(
        inputs={'height': list(range(1, 18))},
        expected=72,
        note='length 17 = 2^4 + 1, increasing, (i + 1) * (16 - i) peaks at 8 * 9',
    ),
    # Value extremes
    Case(inputs={'height': [MAX_HEIGHT, MAX_HEIGHT]}, expected=MAX_HEIGHT, note='two lines at the upper bound'),
    Case(inputs={'height': [0, MAX_HEIGHT, 0, 0, MAX_HEIGHT, 0]}, expected=3 * MAX_HEIGHT,
         note='zeros around the only pair that holds water'),
    # Maximum length
    Case(
        inputs={'height': [MAX_HEIGHT] * MAX_LEN},
        expected=MAX_HEIGHT * (MAX_LEN - 1),
        note='max length, every line at the upper bound, the widest pair wins',
    ),
    Case(
        inputs={'height': [0] + [MAX_HEIGHT] * (MAX_LEN - 2) + [0]},
        expected=MAX_HEIGHT * (MAX_LEN - 3),
        note='max length, zero lines at both ends, the tall lines 1 and n - 2 win',
    ),
]


def reference(height: list[int]) -> int:
    """Try every pair, grouped by width d: the best pair at width d holds max(min(h[i], h[i + d])) * d."""
    values = np.array(height, dtype=np.int32)  # heights fit; the product with d is a Python int
    n = len(values)
    return max(int(np.minimum(values[:n - d], values[d:]).max()) * d for d in range(1, n))


def generate(rng, n: int) -> dict[str, list[int]]:
    """n heights in [0, bound]; small bounds force many ties and zeros."""
    bound = int(rng.choice([1, 10, MAX_HEIGHT]))
    return {'height': rng.integers(0, bound, size=n, endpoint=True).tolist()}


run(
    title='11. Container With Most Water',
    cases=cases,
    reference=reference,
    generate=generate,
    sizes=(2, MAX_LEN),
)
