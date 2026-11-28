"""Judge for 1480. Running Sum of 1d Array.

Inside this folder:

    python judge.py            # grade answer() in draft.py
    python judge.py other.py   # grade answer() in another file
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # make the shared harness importable
from harness import Case, run  # noqa: E402

# Constraints from PROBLEM.md
MAX_LEN = 1000  # 1 <= len(nums) <= MAX_LEN
MAX_ABS = 10**6  # -MAX_ABS <= nums[i] <= MAX_ABS

cases = [
    # Examples from PROBLEM.md
    Case(inputs={'nums': [1, 2, 3, 4]}, expected=[1, 3, 6, 10], note='example 1'),
    Case(inputs={'nums': [7]}, expected=[7], note='example 2, a single element'),
    Case(inputs={'nums': [3, -5, 0, 2, -1]}, expected=[3, -2, -2, 0, -1], note='example 3, mixed signs'),
    # Small edge cases
    Case(inputs={'nums': [0]}, expected=[0], note='a single zero must not be dropped'),
    Case(inputs={'nums': [5, -5]}, expected=[5, 0], note='two elements, the sum returns to zero'),
    Case(inputs={'nums': [0, 4, 0, -4, 0]}, expected=[0, 4, 4, 0, 0], note='zeros at both ends, flat sums'),
    Case(inputs={'nums': [5, 5, 5, 5]}, expected=[5, 10, 15, 20], note='repeated values'),
    Case(inputs={'nums': [-1, -2, -3, -4]}, expected=[-1, -3, -6, -10], note='all negative values'),
    Case(
        inputs={'nums': [1, -2, 3, -4, 5, -6, 7, -8, 9, -10, 11, -12, 13, -14, 15, -16, 17]},
        expected=[1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7, 8, -8, 9],
        note='length 17 = 2^4 + 1, alternating signs',
    ),
    # Maximum length; result[k - 1] is simply k times the repeated value
    Case(
        inputs={'nums': [MAX_ABS] * MAX_LEN},
        expected=[MAX_ABS * k for k in range(1, MAX_LEN + 1)],
        note='max length, every value at the upper bound',
    ),
    Case(
        inputs={'nums': [-MAX_ABS] * MAX_LEN},
        expected=[-MAX_ABS * k for k in range(1, MAX_LEN + 1)],
        note='max length, every value at the lower bound',
    ),
    Case(
        inputs={'nums': [MAX_ABS - 1] * MAX_LEN},
        expected=[(MAX_ABS - 1) * k for k in range(1, MAX_LEN + 1)],
        note='max length, odd sums above 2^24 that float32 cannot hold',
    ),
]


def reference(nums: list[int]) -> list[int]:
    """Straight from the definition: result[i] is the sum of the first i + 1 elements."""
    return [sum(nums[:i + 1]) for i in range(len(nums))]


def generate(rng, n: int) -> dict[str, list[int]]:
    """n values drawn uniformly from the whole range [-MAX_ABS, MAX_ABS]."""
    return {'nums': rng.integers(-MAX_ABS, MAX_ABS, size=n, endpoint=True).tolist()}


run(
    title='1480. Running Sum of 1d Array',
    cases=cases,
    reference=reference,
    generate=generate,
    sizes=(1, MAX_LEN),
    trials=200,
)
