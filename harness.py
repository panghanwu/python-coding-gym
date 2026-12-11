"""Shared judge engine for python-coding-gym.

Each problem folder holds a thin `judge.py` that declares its test data and calls `run()`.
Inside a problem folder:

    python judge.py            # grade answer() in draft.py
    python judge.py other.py   # grade answer() in another file

The judge runs the hand-written cases, then seeded random cases checked against a trusted
reference. answer() runs in a worker process, so a call over TIME_LIMIT can be stopped; grading
ends there. When every case passes, it measures the time and peak memory of one call at the
largest allowed input. The result is printed and saved, together with the graded source code,
as report-YYMMDDHHMMSS.md in the problem folder.
"""
import collections.abc
import gc
import math
import multiprocessing
import os
import pickle
import platform
import reprlib
import runpy
import sys
import time
import traceback
import tracemalloc
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, NoReturn

import numpy as np
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

FUNCTION = 'answer'  # the function every draft defines
SEED = 3345678
TIME_LIMIT = 30  # seconds one call of answer() may take before grading stops

# Timing knobs, in seconds
TIMING_BUDGET = 0.02  # repeat a call until this much call time accumulates
TIMING_WALL = 0.25  # but never spend longer than this on one measurement (input copies included)

console = Console(highlight=False)


@dataclass
class Case:
    """A hand-written test case."""

    inputs: dict[str, Any]  # keyword arguments passed to answer()
    expected: Any  # the correct return value
    note: str = ''  # short label shown when the case fails


@dataclass
class _Outcome:
    passed: int  # number of cases passed
    total: int
    heading: str  # e.g. 'Wrong answer on case 3 (example 3)'
    rows: list[tuple[str, str]]  # (label, text) lines shown under the heading
    failed: bool


def run(
    *,
    title: str,
    cases: Sequence[Case],
    reference: Callable[..., Any],
    generate: Callable[[np.random.Generator, int], dict[str, Any]],
    sizes: tuple[int, int],
    trials: int = 100,
    check: Callable[[Any, Any, dict[str, Any]], bool] | None = None,
) -> None:
    """Grade answer() in the file named on the command line (default: draft.py), report and exit.

    Args:
        title: Shown in the report header, e.g. '1480. Running Sum of 1d Array'.
        cases: Hand-written cases (examples, edge cases). Their `expected` values come from
            reasoning about the problem, not from running a solution. `reference` must agree
            with every one of them, otherwise the judge stops with an error.
        reference: A trusted, obviously correct implementation (usually a brute force) taking
            the same keyword arguments as answer(). It produces the expected values of the
            random cases.
        generate: `generate(rng, n)` returns the keyword arguments of one valid random input of
            size n; what n measures is up to the problem (e.g. len(nums)). It must respect the
            value constraints: draw with the numpy Generator `rng`, then convert with `.tolist()`.
        sizes: (smallest, largest) n allowed by the constraints. Random cases draw n
            log-uniformly in this range and always include both ends; time and memory use the largest.
        trials: Number of random cases.
        check: `check(got, expected, inputs) -> bool`, for float tolerance or problems with
            several valid answers. The default turns numpy arrays, numpy scalars and tuples into
            plain Python values, then requires equal values of the same type: 1.0 or True does
            not count as 1.
    """
    if multiprocessing.current_process().name != 'MainProcess':
        return  # the grading worker re-imports judge.py on start-up; only the parent judges
    check = check or _same
    here = Path(sys.argv[0]).resolve().parent
    target = _target(sys.argv[1:], here)

    # The reference must reproduce every hand-written answer before it is trusted
    for number, case in enumerate(cases, start=1):
        got = reference(**_clone(case.inputs))
        if not check(got, case.expected, case.inputs):
            _abort(
                f'judge error: reference disagrees with case {number} ({case.note})\n'
                f'  input      {_show_inputs(case.inputs)}\n'
                f'  expected   {_show(case.expected)}\n'
                f'  reference  {_show(got)}'
            )
    rng = np.random.default_rng(SEED)
    all_cases = list(cases) + _random_cases(rng, generate, reference, sizes, trials)

    try:
        namespace = runpy.run_path(str(target), run_name='__draft__')
    except Exception as error:
        _abort(f'could not load {target.name}\n' + _describe_error(error, target))
    fn = namespace.get(FUNCTION)
    if not callable(fn):
        _abort(f'{target.name} has no function named {FUNCTION}()')

    with console.status(f'Grading {FUNCTION}() in {target.name} ...'):
        outcome = _grade(all_cases, check, target)
        if not outcome.failed:
            inputs = generate(np.random.default_rng([SEED, sizes[1]]), sizes[1])
            outcome.rows = [
                ('time', f'{_format_seconds(_seconds_per_call(fn, inputs))} per call at n={sizes[1]}'),
                ('memory', f'{_format_bytes(_peak_bytes(fn, inputs))} peak at n={sizes[1]}'),
            ]

    report = _write_report(here, title, target, outcome, len(cases))
    _print_outcome(title, target, outcome, report)
    sys.exit(1 if outcome.failed else 0)


# Loading the target

def _target(args: list[str], here: Path) -> Path:
    """Resolve the file to grade: an argument relative to cwd or to the problem folder."""
    if len(args) > 1:
        _abort('usage: python judge.py [file.py]    (default: draft.py)')
    path = Path(args[0]) if args else here / 'draft.py'
    if not path.exists() and not path.is_absolute() and (here / path).exists():
        path = here / path
    if not path.is_file() or path.suffix != '.py':
        _abort(f'not a .py file: {path}')
    return path.resolve()


# Test data

def _random_cases(rng, generate, reference, sizes, trials) -> list[Case]:
    """Random inputs with log-uniform sizes (small sizes are common), both ends included."""
    low, high = sizes
    ns = [low, high][:trials] + [
        round(math.exp(rng.uniform(math.log(low + 1), math.log(high + 1)))) - 1
        for _ in range(trials - 2)
    ]
    cases = []
    for n in ns:
        inputs = generate(rng, n)
        try:
            expected = reference(**_clone(inputs))
        except Exception as error:
            _abort(f'judge error: reference failed on a random input (n={n})\n'
                   f'  input  {_show_inputs(inputs)}\n  error  {type(error).__name__}: {error}')
        cases.append(Case(inputs, expected, f'random, n={n}'))
    return cases


def _clone(inputs: dict[str, Any]) -> dict[str, Any]:
    """Deep-copy plain data quickly, so an answer() that mutates its input cannot affect other runs."""
    return pickle.loads(pickle.dumps(inputs, pickle.HIGHEST_PROTOCOL))


# Grading

def _grade(cases: Sequence[Case], check, target: Path) -> _Outcome:
    """Run every case in a worker process; keep the first failure, stop at the time limit."""
    passed, heading, rows = 0, 'Performance', []
    channel, worker_end = multiprocessing.Pipe()
    worker = multiprocessing.Process(target=_worker, args=(worker_end, target, check), daemon=True)
    worker.start()
    worker_end.close()  # keep only the worker's copy open, so its death reads as EOFError here
    try:
        channel.recv()  # the worker has loaded answer()
        for number, case in enumerate(cases, start=1):
            note = f' ({case.note})' if case.note else ''
            channel.send(case)
            if not channel.poll(TIME_LIMIT):
                if not rows:
                    heading = f'Time limit exceeded on case {number}{note}'
                    rows = [('input', _show_inputs(case.inputs)), ('limit', f'{TIME_LIMIT} s per call')]
                else:
                    rows.append(('limit', f'case {number}{note} took over {TIME_LIMIT} s'))
                rows.append(('ran', f'{number - 1}/{len(cases)} cases, then grading stopped'))
                return _Outcome(passed, len(cases), heading, rows, failed=True)
            failure = channel.recv()
            if failure is None:
                passed += 1
            elif not rows:
                kind, rows = failure
                heading = f'{kind} on case {number}{note}'
    except EOFError:
        _abort(f'the grading process stopped unexpectedly: does {FUNCTION}() exit Python?')
    finally:
        worker.kill()
    return _Outcome(passed, len(cases), heading, rows, failed=passed < len(cases))


def _worker(channel, target: Path, check) -> None:
    """Load answer(), then judge each case the parent sends until it kills this process."""
    fn = runpy.run_path(str(target), run_name='__draft__')[FUNCTION]
    channel.send('ready')
    while True:
        channel.send(_judge(fn, channel.recv(), check, target))


def _judge(fn, case: Case, check, target: Path) -> tuple[str, list[tuple[str, str]]] | None:
    """None when answer() gets the case right, else the kind of failure and its rows."""
    try:
        got = fn(**_clone(case.inputs))
    except Exception as error:
        return 'Runtime error', [('input', _show_inputs(case.inputs))] + _error_rows(error, target)
    try:
        if check(got, case.expected, case.inputs):
            return None
    except Exception:
        pass
    # Render now: answer() may keep mutating `got` in later calls
    rows = [('input', _show_inputs(case.inputs)), ('expected', _show(case.expected)), ('got', _show(got))]
    hint = _safe_hint(got, case.expected)
    if hint:
        rows.append(('hint', hint))
    return 'Wrong answer', rows


def _normalize(value: Any) -> Any:
    """Turn numpy arrays, numpy scalars and tuples into plain Python values."""
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, (list, tuple)):
        return [_normalize(item) for item in value]
    return value


def _same(got: Any, expected: Any, inputs: dict[str, Any]) -> bool:
    return _strictly_equal(_normalize(got), _normalize(expected))


def _strictly_equal(a: Any, b: Any) -> bool:
    """Equality that also tells int, float and bool apart (in Python 1 == 1.0 == True)."""
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_strictly_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, (bool, int, float)) or isinstance(b, (bool, int, float)):
        return type(a) is type(b) and a == b
    return a == b


# Timing

def _seconds_per_call(fn, inputs: dict[str, Any]) -> float:
    """Fastest of repeated calls, each on a fresh copy of the inputs.

    The minimum is the least noisy estimate: interruptions only ever add time (as in timeit).
    """
    times, wall_start = [], time.perf_counter()
    gc_was_enabled = gc.isenabled()
    gc.disable()  # garbage collection pauses would add noise
    try:
        while not times or (
            (sum(times) < TIMING_BUDGET or len(times) < 3)
            and time.perf_counter() - wall_start < TIMING_WALL
        ):
            fresh = _clone(inputs)
            start = time.perf_counter()
            fn(**fresh)
            times.append(time.perf_counter() - start)
    finally:
        if gc_was_enabled:
            gc.enable()
    return min(times)


def _peak_bytes(fn, inputs: dict[str, Any]) -> int:
    """Peak memory Python and NumPy allocate during one call (inputs excluded)."""
    fresh = _clone(inputs)
    tracemalloc.start()
    try:
        fn(**fresh)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


# Output: a rich terminal view and a markdown report

def _print_outcome(title: str, target: Path, outcome: _Outcome, report: Path) -> None:
    color = 'red' if outcome.failed else 'green'
    console.print()
    console.print(Text.assemble((' FAIL ' if outcome.failed else ' PASS ', f'bold white on {color}'),
                                '  ', (title, 'bold')))
    console.print(Text(f'{target.name} | {outcome.passed}/{outcome.total} cases passed | seed {SEED}',
                       style='dim'))
    grid = Table.grid(padding=(0, 2))
    grid.add_column(style=f'bold {color}')
    grid.add_column()
    for label, value in outcome.rows:
        grid.add_row(label, Text(value))  # Text() keeps brackets in data from being read as markup
    console.print(Panel(grid, title=Text(outcome.heading, style='bold'), title_align='left',
                        border_style=color, expand=False))
    console.print(Text(f'report saved to {report.name}', style='dim'))


def _write_report(folder: Path, title: str, target: Path, outcome: _Outcome, hand_written: int) -> Path:
    now = datetime.now()
    path = folder / f'report-{now:%y%m%d%H%M%S}.md'
    verdict = '❌ FAIL' if outcome.failed else '✅ PASS'
    random_count = outcome.total - hand_written
    width = max(len(label) for label, _ in outcome.rows) + 2
    lines = [
        f'# {verdict} · {title}',
        '',
        f'**{outcome.passed}/{outcome.total}** cases passed '
        f'({hand_written} hand-written + {random_count} random, seed {SEED})',
        '',
        f'### {outcome.heading}',
        '',
        '```text',
        *(f'{label:<{width}}{value}' for label, value in outcome.rows),
        '```',
        '',
    ]
    lines += [
        '## Submission',
        '',
        '```python',
        target.read_text(encoding='utf-8').rstrip(),
        '```',
        '',
        '---',
        '',
        f'Graded `{target.name}` on {now:%Y-%m-%d %H:%M:%S} · '
        f'Python {platform.python_version()}, NumPy {np.__version__} · '
        f'{platform.platform()}, {platform.machine()}, {os.cpu_count()} CPUs',
        '',
    ]
    path.write_text('\n'.join(lines), encoding='utf-8')
    return path


# Text helpers (ASCII only in what reaches the terminal, so every console shows it correctly)

_repr = reprlib.Repr(maxlist=12, maxtuple=12, maxstring=80, maxother=80)


def _show(value: Any) -> str:
    value = _normalize(value)
    text = _repr.repr(value)
    if isinstance(value, list) and len(value) > _repr.maxlist:
        text += f'  (length {len(value)})'
    return text


def _show_inputs(inputs: dict[str, Any]) -> str:
    return ', '.join(f'{key}={_show(value)}' for key, value in inputs.items())


def _format_seconds(seconds: float) -> str:
    if seconds < 1e-3:
        return f'{seconds * 1e6:.1f} us'
    if seconds < 1:
        return f'{seconds * 1e3:.1f} ms'
    return f'{seconds:.2f} s'


def _format_bytes(size: int) -> str:
    for unit in ('B', 'KB', 'MB'):
        if size < 1024:
            return f'{size:.0f} {unit}' if unit == 'B' else f'{size:.1f} {unit}'
        size /= 1024
    return f'{size:.1f} GB'


def _safe_hint(got: Any, expected: Any) -> str | None:
    try:
        return _hint(got, expected)
    except Exception:  # a hint is a courtesy; never let it crash the judge
        return None


def _hint(got: Any, expected: Any) -> str | None:
    if got is None:
        return 'the function returned None: missing `return`?'
    if isinstance(got, collections.abc.Iterator):
        return 'got a lazy iterator: wrap it in list(...)'
    got, expected = _normalize(got), _normalize(expected)
    if not (isinstance(got, list) and isinstance(expected, list)):
        return _type_hint(got, expected)
    if len(got) != len(expected):
        return f'got {len(got)} items, expected {len(expected)}'
    for index, (item, want) in enumerate(zip(got, expected)):
        if not _strictly_equal(item, want):
            return f'first difference at index {index}: ' + (
                _type_hint(item, want) or f'got {item!r}, expected {want!r}')
    return None


def _type_hint(got: Any, expected: Any) -> str | None:
    """Explain a mismatch that is only about the type, e.g. 3.0 where 3 was expected."""
    if type(got) is not type(expected) and got == expected:
        return f'got {type(got).__name__} {got!r}, expected {type(expected).__name__} {expected!r}'
    return None


def _error_rows(error: Exception, target: Path) -> list[tuple[str, str]]:
    """The exception line plus the innermost frame inside the graded file, if any."""
    rows = [('error', ''.join(traceback.format_exception_only(error)).strip().splitlines()[-1])]
    frames = [frame for frame in traceback.extract_tb(error.__traceback__) if frame.filename == str(target)]
    if frames:
        frame = frames[-1]
        rows.append(('where', f'{target.name}, line {frame.lineno}, in {frame.name}'))
        if frame.line:
            rows.append(('code', frame.line))
    return rows


def _describe_error(error: Exception, target: Path) -> str:
    """Plain text for load errors; a SyntaxError keeps its caret pointer."""
    if isinstance(error, SyntaxError):
        return ''.join(traceback.format_exception_only(error)).rstrip()
    return '\n'.join(f'  {label:<9} {value}' for label, value in _error_rows(error, target))


def _abort(message: str) -> NoReturn:
    console.print(Text(message, style='red'), soft_wrap=True)
    sys.exit(2)
