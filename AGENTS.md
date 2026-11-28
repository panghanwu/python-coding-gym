# AGENTS.md

## Positioning

python-coding-gym is a practice gym, not an application engineering project. Every implementation stays lightweight, concise, sharp and easy to understand: a colleague should be able to read any file in one sitting.

- Python 3.13+ only; no backward-compatibility code.
- Works on every OS (macOS, Linux, Windows): use portable, general-purpose methods.
- Prose is in English.

## Practice flow

Read `PROBLEM.md` (optionally `solution.ipynb`) → write `answer()` in `draft.py` → run `python judge.py` → read `report-YYMMDDHHMMSS.md`.

## Adding a problem

Run every step to the end in one go; the user reviews the finished problem.

1. Read one or two existing problem folders and confirm they match the rules below. If they disagree, ask before writing anything.
2. Look the problem up in `kaysss-leetcode-problem-set.csv` (`frontendQuestionId`, `title`, `titleSlug`, `difficulty`, `paidOnly`). Never take a number or title from memory: recalled LeetCode numbers are unreliable.
3. Create the folder `<id>-<titleSlug>/`, with `id` zero-padded to 4 digits, e.g. `1480-running-sum-of-1d-array/`.
4. Write `PROBLEM.md` and `draft.py`.
5. Write `solution.ipynb` and execute it.
6. Have an independent subagent write `judge.py` (see below).
7. Verify: every tier of `solution.ipynb`, pasted in as `answer()`, gets PASS; the blank `draft.py` gets FAIL with the missing-`return` hint; deliberately buggy drafts each get FAIL.
8. Delete the `report-*.md` files the verification produced, and leave `draft.py` blank.

Look up references on the web when needed (e.g. the Crash Course taxonomy for tags); they inform the problem, but everything is still written in our own words.

Shared judging logic lives in the root `harness.py`; a problem folder holds only `PROBLEM.md`, `solution.ipynb`, `draft.py` and `judge.py`.

## Solution tiers

Tiers appear only in `solution.ipynb`, as references. Nothing else mentions them.

1. `naive`: plain brute force.
2. `advance`: best complexity in plain Python.
3. `tricky`: a magic number or a mathematical identity, not a built-in or a language trick. Leave it out when the problem has none.
4. `numpy_vanilla`: basic array operations only, no high-level helpers (e.g. no `np.cumsum` for a prefix sum). Leave it out when NumPy does not fit the problem.
5. `numpy_idiomatic`: the way an experienced NumPy user writes it. Leave it out together with `numpy_vanilla`.

## PROBLEM.md

LeetCode's page layout, in our own words: never copy LeetCode's text, and add no source link.

1. `# <id>. <exact title>`
2. One line: difficulty and tags, e.g. `` `Easy` `#arrays-and-strings` `#prefix-sum` ``. Tags follow the LeetCode "Crash Course - Data Structures and Algorithms" taxonomy as `#<unit>` `#<sub-unit>`, lowercase and hyphenated, using the course's own names (`#hashing`, not `#hash-table`), without carrier tags such as `#array` or `#string`.
3. The statement: one short paragraph.
4. `**Example N:**`, each a ```` ```text ```` block with `Input:`, `Output:` and an `Explanation:` line. At least two, one of them an edge case; the same examples open the judge's hand-written cases and the notebook's `example()`.
5. `**Constraints:**` as a bullet list.
6. Hints, each collapsed: `<details>` / `<summary>Hint N</summary>`.

## solution.ipynb

- `# <title>: Reference Solutions`, then `## Setup` with the imports and the example loader:

  ```python
  def example(index: int = 0):
      cases = [
          {'nums': [1, 2, 3, 4], 'expected': [1, 3, 6, 10]},
      ]
      return SimpleNamespace(**cases[index])
  ```

  Fields match the problem's variable names, the answer is always `expected`, dictionary fields are aligned.
- Then one section per tier: `## N. <Tier>` and only the complexity line, `` `Time O(...) | Space O(...)` ``. No prose. Space counts extra memory beyond the result. Number the sections consecutively when a tier is left out.
- One solution per tier: the best, most elegant one. It is a function named after the tier, followed by `given = example(i)` and a call as the cell's last expression (no `print`).
- Commit the notebook executed, so GitHub shows the outputs.

## draft.py

Exactly this, with the problem's signature:

```python
import numpy as np


def answer(nums: list[int]) -> list[int]:
    """Your answer here"""
```

## judge.py

- Thin: hand-written `Case`s, a `reference`, a `generate(rng, n)` and one `run(...)` call; see the `run()` docstring in `harness.py`.
- An independent subagent writes it from `PROBLEM.md`, `draft.py` and `harness.py` only, never seeing the solutions, so a misreading cannot be shared by solutions and tests.
- Hand-written `expected` values come from reasoning, not from running code; large cases use closed forms. `reference` is an obviously correct brute force. `generate` draws with the numpy Generator and returns plain lists via `.tolist()`.

## Lessons learned

- The default comparison is type-strict: `1.0` or `True` does not count as `1`. Integer problems would otherwise accept float results.
- Cover sizes just past a power of two (e.g. n = 17): doubling-step algorithms often stop one step short there.
- A wrong answer is rendered as soon as it happens; an `answer()` that mutates its result later must not change the report.
- The judge does not estimate complexity: fits from timings were noisy and cannot tell O(1) from O(log n) or O(n) from O(n log n). It reports time (fastest of repeated calls) and peak memory (`tracemalloc`) at the largest n; complexity lives in `solution.ipynb`.
- Slicing copies: `sum(nums[:i + 1])` costs O(n) space, not O(1).
