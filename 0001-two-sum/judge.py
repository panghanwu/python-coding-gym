"""Judge for 1. Two Sum.

Inside this folder:

    python judge.py            # grade answer() in draft.py
    python judge.py other.py   # grade answer() in another file
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # make the shared harness importable
from harness import Case, _normalize, _strictly_equal, run  # noqa: E402

# Constraints from PROBLEM.md
MAX_LEN = 10**4  # 2 <= len(nums) <= MAX_LEN
MAX_ABS = 10**9  # -MAX_ABS <= nums[i], target <= MAX_ABS

cases = [
    # Examples from PROBLEM.md
    Case(inputs={'nums': [4, 9, 1, 6], 'target': 7}, expected=[2, 3], note='example 1'),
    Case(inputs={'nums': [5, 5], 'target': 10}, expected=[0, 1], note='example 2, equal values'),
    Case(inputs={'nums': [3, 1, 5], 'target': 6}, expected=[1, 2], note='example 3, 3 + 3 is not allowed'),
    # Small edge cases
    Case(inputs={'nums': [-3, -4], 'target': -7}, expected=[0, 1], note='two negative values'),
    Case(inputs={'nums': [0, 4, 0], 'target': 0}, expected=[0, 2], note='two zeros form the pair'),
    Case(inputs={'nums': [0, 3, -3], 'target': 0}, expected=[1, 2], note='a single zero cannot pair with itself'),
    Case(inputs={'nums': [-2, 5, 2, 8], 'target': 0}, expected=[0, 2], note='x and -x'),
    Case(inputs={'nums': [3, 3, 1, 3, 8], 'target': 9}, expected=[2, 4], note='duplicates outside the pair'),
    Case(inputs={'nums': [1, 4, 2, 4, 9], 'target': 8}, expected=[1, 3], note='equal values apart'),
    Case(
        inputs={'nums': [1] + [100 * k for k in range(1, 16)] + [2], 'target': 3},
        expected=[0, 16],
        note='length 17 = 2^4 + 1, the pair at both ends',
    ),
    # Value extremes; target - nums[0] reaches -2 * MAX_ABS and 2 * MAX_ABS
    Case(inputs={'nums': [MAX_ABS, -MAX_ABS], 'target': 0}, expected=[0, 1], note='both value bounds'),
    Case(inputs={'nums': [MAX_ABS, -MAX_ABS, 0], 'target': -MAX_ABS}, expected=[1, 2], note='lowest target'),
    Case(inputs={'nums': [-MAX_ABS, 0, MAX_ABS], 'target': MAX_ABS}, expected=[1, 2], note='highest target'),
    # Maximum length
    Case(
        inputs={'nums': [-MAX_ABS] * (MAX_LEN - 2) + [3, 4], 'target': 7},
        expected=[MAX_LEN - 2, MAX_LEN - 1],
        note='max length, one repeated value, the pair at the very end',
    ),
    # Evens plus one odd value: the only odd sum is 1 + 2 * (MAX_LEN - 1)
    Case(
        inputs={'nums': [1] + [2 * k for k in range(1, MAX_LEN)], 'target': 2 * MAX_LEN - 1},
        expected=[0, MAX_LEN - 1],
        note='max length, distinct values, the pair at both ends',
    ),
]


def check(got, expected, inputs) -> bool:
    """The two indices in either order, compared as strictly as the default (1.0 is not 1)."""
    got = _normalize(got)
    return isinstance(got, list) and (
        _strictly_equal(got, expected) or _strictly_equal(got[::-1], expected))


def reference(nums: list[int], target: int) -> list[int]:
    """Try every pair i < j; numpy only scans the partners of each nums[i] at once."""
    values = np.array(nums, dtype=np.int64)
    for i in range(len(values) - 1):
        hits = np.flatnonzero(values[i] + values[i + 1:] == target)
        if hits.size:
            return [i, i + 1 + int(hits[0])]
    raise ValueError('no pair sums to target')


def generate(rng, n: int) -> dict:
    """A random pair summing to target, plus n - 2 fillers that can never complete another pair.

    Values {v, target - v} form a class: within a class the fillers all take one side (chosen by
    the parity of the smaller member), so no two fillers sum to target. Fillers in the answer's
    class or equal to target / 2 are dropped. Small bounds force many duplicates.
    """
    bound = int(rng.choice([10, 1000, MAX_ABS]))
    target = int(rng.integers(-bound, bound, endpoint=True))
    a = int(rng.integers(max(-bound, target - bound), min(bound, target + bound), endpoint=True))
    b = target - a
    fillers = np.empty(0, dtype=np.int64)
    while fillers.size < n - 2:
        v = rng.integers(-bound, bound, size=2 * n, endpoint=True)
        low = np.minimum(v, target - v)
        both = np.abs(target - v) <= bound  # the partner value is drawable too
        v = np.where(both, np.where(low % 2 == 0, low, target - low), v)
        v = v[(v != a) & (v != b) & (2 * v != target)]
        fillers = np.concatenate([fillers, v])
    nums = rng.permutation(np.concatenate([[a, b], fillers[:n - 2]]))
    return {'nums': nums.tolist(), 'target': target}


run(
    title='1. Two Sum',
    cases=cases,
    reference=reference,
    generate=generate,
    sizes=(2, MAX_LEN),
    check=check,
)
