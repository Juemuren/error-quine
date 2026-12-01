#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
#
# [tool.ty.environment]
# extra-paths = ["."]
# ///
"""
Sample random strings and measure convergence.
"""

import csv
import random
import string
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile

from utils import (
    DEFAULT_FILE,
    InterpreterArgs,
    basic_parser,
    find_fixed_point,
    run_main,
)

STATUSES = (
    "fixed_point",
    "cycle",
    "max_iterations",
)
CSV_ROWS = [
    "seed",
    "sample",
    "initial_string",
    "status",
    "iterations",
]
FIGURE_SIZE = (10, 4)


class Args(InterpreterArgs):
    verbose: bool
    samples: int
    length: int
    alphabet: str
    seed: int | None
    max_iterations: int
    csv: Path | None
    plot: Path | None


def parse_args() -> Args:
    parser = basic_parser(__doc__)
    parser.add_argument(
        "-s",
        "--seed",
        type=int,
        help="random seed (generated if omitted)",
    )
    parser.add_argument(
        "-c",
        "--alphabet",
        default=string.ascii_letters + string.digits + string.punctuation + " ",
        help="characters to sample from",
    )
    parser.add_argument(
        "-l",
        "--length",
        type=int,
        default=16,
        help="characters per sample",
    )
    parser.add_argument(
        "-n",
        "--samples",
        type=int,
        default=100,
        help="number of samples",
    )
    parser.add_argument(
        "-m",
        "--max-iterations",
        type=int,
        default=100,
        help="iteration limit per sample",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="show each result as it completes",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        metavar="FILE",
        help="write per-sample results",
    )
    parser.add_argument(
        "--plot",
        type=Path,
        metavar="FILE",
        help="save convergence and iteration charts",
    )
    args = Args()
    parser.parse_args(namespace=args)

    if args.samples <= 0:
        parser.error("--samples must be positive")
    if args.length < 0 or args.max_iterations < 0:
        parser.error("--length and --max-iterations must be non-negative")
    if not args.alphabet:
        parser.error("--alphabet must not be empty")
    return args


def sample_results(
    args: Args,
    seed: int,
) -> list[tuple[int, str, str, int]]:
    results: list[tuple[int, str, str, int]] = []
    rng = random.Random(seed)

    with TemporaryDirectory() as directory, TemporaryFile() as output:
        path = Path(directory).absolute() / DEFAULT_FILE
        command = [
            args.interpreter,
            *args.interpreter_args,
            str(path),
        ]

        for sample in range(1, args.samples + 1):
            initial = "".join(rng.choices(args.alphabet, k=args.length))
            path.write_text(initial, encoding="utf-8", newline="")
            result = find_fixed_point(
                command,
                path,
                output,
                args.max_iterations,
            )

            if args.verbose:
                print(
                    f"{sample}/{args.samples}: {initial!r} "
                    f"-> {result.status} ({result.iterations} iterations)",
                    flush=True,
                )

            results.append(
                (
                    sample,
                    initial,
                    result.status,
                    result.iterations,
                )
            )

    return results


def print_summary(
    seed: int,
    samples: int,
    counts: Counter[str],
    fixed_point_iterations: Counter[int],
) -> None:
    print(f"Seed: {seed}")
    print(f"Samples: {samples}")
    print("Convergence status:")
    for status in STATUSES:
        count = counts[status]
        print(f"  {status}: {count} ({count / samples:.2%})")
    fixed_point_count = counts["fixed_point"]
    if fixed_point_count > 0:
        print("Fixed point iterations:")
        for iterations, count in sorted(fixed_point_iterations.items()):
            print(f"  {iterations}={count} ({count / fixed_point_count:.2%})")


def plot_summary(
    path: Path,
    samples: int,
    counts: Counter[str],
    fixed_point_iterations: Counter[int],
) -> None:
    from matplotlib import pyplot as plt
    from matplotlib.ticker import MaxNLocator, PercentFormatter

    fig, (status_ax, iterations_ax) = plt.subplots(
        ncols=2,
        figsize=FIGURE_SIZE,
        layout="constrained",
    )
    try:
        shares = [counts[status] / samples for status in STATUSES]
        status_ax.bar_label(
            status_ax.bar(STATUSES, shares),
            labels=[f"{share:.1%}" for share in shares],
        )
        status_ax.set(
            title="Convergence status",
            ylabel="Share of samples",
            ylim=(0, 1.1),
        )
        status_ax.yaxis.set_major_formatter(PercentFormatter(xmax=1))

        iterations_ax.set(
            title="Fixed point iterations",
            xlabel="Iterations",
            ylabel="Share of fixed-point samples",
            ylim=(0, 1.1),
        )
        if fixed_point_iterations:
            iterations = sorted(fixed_point_iterations)
            fixed_point_count = counts["fixed_point"]
            shares = [fixed_point_iterations[i] / fixed_point_count for i in iterations]
            iterations_ax.bar_label(
                iterations_ax.bar(iterations, shares),
                labels=[f"{share:.1%}" for share in shares],
            )
            iterations_ax.yaxis.set_major_formatter(PercentFormatter(xmax=1))
            iterations_ax.set_xlim(iterations[0] - 1, iterations[-1] + 1)
            iterations_ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        else:
            iterations_ax.set_axis_off()
            iterations_ax.text(
                0.5,
                0.5,
                "No fixed points",
                ha="center",
                va="center",
                transform=iterations_ax.transAxes,
            )
        fig.savefig(path)
    finally:
        plt.close(fig)


def write_csv(
    path: Path,
    seed: int,
    results: Iterable[tuple[int, str, str, int]],
) -> None:
    with path.open("w", encoding="utf-8", newline="") as report:
        writer = csv.writer(report)
        writer.writerow(CSV_ROWS)
        writer.writerows((seed, *result) for result in results)


def main() -> int:
    args = parse_args()
    seed = args.seed if args.seed is not None else random.SystemRandom().getrandbits(64)

    results = sample_results(args, seed)

    counts = Counter(status for _, _, status, _ in results)
    fixed_point_iterations = Counter(
        iterations for _, _, status, iterations in results if status == "fixed_point"
    )

    if args.csv is not None:
        print("--- CSV ---")
        print(f"Saving {args.csv}")
        write_csv(
            args.csv,
            seed,
            results,
        )
        print(f"Saved {args.csv}")

    if args.plot is not None:
        print("--- Plot ---")
        print(f"Saving {args.plot}")
        plot_summary(
            args.plot,
            args.samples,
            counts,
            fixed_point_iterations,
        )
        print(f"Saved {args.plot}")

    print("--- Summary ---")
    print_summary(
        seed,
        args.samples,
        counts,
        fixed_point_iterations,
    )

    return 0


if __name__ == "__main__":
    run_main(main)
