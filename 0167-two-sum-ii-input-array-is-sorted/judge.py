"""Judge for 167. Two Sum II - Input Array Is Sorted.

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
MAX_LEN = 3 * 10**4  # 2 <= len(numbers) <= MAX_LEN
MAX_ABS = 1000  # -MAX_ABS <= numbers[i], target <= MAX_ABS

cases = [
    # Examples from PROBLEM.md
    Case(inputs={'numbers': [1, 4, 6, 9, 12], 'target': 15}, expected=[3, 4], note='example 1'),
    Case(inputs={'numbers': [-3, -3], 'target': -6}, expected=[1, 2], note='example 2, equal values'),
    Case(inputs={'numbers': [-5, 0, 2, 5, 8], 'target': 0}, expected=[1, 4],
         note='example 3, a single zero cannot pair with itself'),
    # Small edge cases
    Case(inputs={'numbers': [-9, -4, -1, 3], 'target': -13}, expected=[1, 2], note='two negative values'),
    Case(inputs={'numbers': [-4, 0, 0, 3], 'target': 0}, expected=[2, 3], note='two zeros form the pair'),
    Case(inputs={'numbers': [2, 5, 7, 11], 'target': 7}, expected=[1, 2], note='target is itself an element'),
    Case(inputs={'numbers': [1, 2, 4, 4, 9], 'target': 8}, expected=[3, 4], note='equal values inside the array'),
    Case(inputs={'numbers': [1, 3, 3, 3, 6, 8, 8], 'target': 7}, expected=[1, 5], note='duplicates outside the pair'),
    Case(
        inputs={'numbers': [1] + [50 * k for k in range(1, 16)] + [752], 'target': 753},
        expected=[1, 17],
        note='length 17 = 2^4 + 1, the pair at both ends',
    ),
    Case(
        inputs={'numbers': list(range(1, 18)), 'target': 33},
        expected=[16, 17],
        note='length 17 = 2^4 + 1, the pair at the very end',
    ),
    # Value and target bounds
    Case(inputs={'numbers': [-MAX_ABS, MAX_ABS], 'target': 0}, expected=[1, 2], note='both value bounds'),
    Case(inputs={'numbers': [-MAX_ABS, 0, MAX_ABS], 'target': -MAX_ABS}, expected=[1, 2], note='lowest target'),
    Case(inputs={'numbers': [-MAX_ABS, 0, MAX_ABS], 'target': MAX_ABS}, expected=[2, 3], note='highest target'),
    # Maximum length
    Case(
        inputs={'numbers': [-4, -3] + [MAX_ABS] * (MAX_LEN - 2), 'target': -7},
        expected=[1, 2],
        note='max length, the pair at the very start',
    ),
    Case(
        inputs={'numbers': [-MAX_ABS] * (MAX_LEN - 2) + [3, 4], 'target': 7},
        expected=[MAX_LEN - 1, MAX_LEN],
        note='max length, the pair at the very end',
    ),
    Case(
        inputs={'numbers': [-MAX_ABS] + [1] * (MAX_LEN - 2) + [MAX_ABS - 1], 'target': -1},
        expected=[1, MAX_LEN],
        note='max length, the pair at both ends',
    ),
    Case(
        inputs={'numbers': [-MAX_ABS] * (MAX_LEN // 2 - 1) + [1, 2] + [MAX_ABS] * (MAX_LEN // 2 - 1), 'target': 3},
        expected=[MAX_LEN // 2, MAX_LEN // 2 + 1],
        note='max length, the pair in the middle',
    ),
]


def reference(numbers: list[int], target: int) -> list[int]:
    """Try every pair i < j; numpy only scans the partners of each numbers[i] at once."""
    values = np.array(numbers, dtype=np.int32)
    for i in range(len(values) - 1):
        hits = np.flatnonzero(values[i + 1:] == target - values[i])
        if hits.size:
            return [i + 1, i + 2 + int(hits[0])]  # positions count from 1
    raise ValueError('no pair sums to target')


def generate(rng, n: int) -> dict:
    """A random pair summing to target, plus n - 2 fillers that can never complete another pair.

    Of any two values v and target - v, only one side may serve as filler, and never target / 2
    or a value of the pair. Always taking the lower (upper) side puts the pair's larger (smaller)
    value at the end (start) of the array. Fillers repeat, so any n works.
    """
    bound = int(rng.choice([10, 100, MAX_ABS]))
    if rng.random() < 0.25:  # two equal values
        a = b = int(rng.integers(-(bound // 2), bound // 2, endpoint=True))
    else:
        target = int(rng.integers(-bound, bound, endpoint=True))
        a = int(rng.integers(max(-bound, target - bound), min(bound, target + bound), endpoint=True))
        b = target - a
    target = a + b

    pool = np.arange(-bound, bound + 1)
    partner = target - pool
    take_lower = rng.random(2 * bound + 1) < rng.choice([1, 0.5, 0])  # one coin per lower value
    lower = np.minimum(pool, partner)
    chosen = (pool == lower) == take_lower[lower + bound]  # out-of-range partners: see usable
    usable = (np.abs(partner) > bound) | chosen
    pool = pool[usable & (pool != partner) & (pool != a) & (pool != b)]
    fillers = rng.choice(pool, size=n - 2)
    return {'numbers': np.sort(np.concatenate([[a, b], fillers])).tolist(), 'target': target}


run(
    title='167. Two Sum II - Input Array Is Sorted',
    cases=cases,
    reference=reference,
    generate=generate,
    sizes=(2, MAX_LEN),
)
