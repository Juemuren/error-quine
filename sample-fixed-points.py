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
    find_fixed_point,
    interpreter_parser,
    run_main,
)


class Args(InterpreterArgs):
    verbose: bool
    samples: int
    length: int
    alphabet: str
    seed: int | None
    max_iterations: int
    csv: Path | None


def parse_args() -> Args:
    parser = interpreter_parser(
        "Sample random strings and measure convergence.",
    )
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
    args = Args()
    parser.parse_args(namespace=args)

    if args.samples <= 0:
        parser.error("--samples must be positive")
    if args.length < 0 or args.max_iterations < 0:
        parser.error("--length and --max-iterations must be non-negative")
    if not args.alphabet:
        parser.error("--alphabet must not be empty")
    return args


def write_csv(
    path: Path, seed: int, results: Iterable[tuple[int, str, str, int]]
) -> None:
    with path.open("w", encoding="utf-8", newline="") as report:
        writer = csv.writer(report)
        writer.writerow(["seed", "sample", "initial_string", "status", "iterations"])
        writer.writerows((seed, *result) for result in results)


def main() -> int:
    args = parse_args()
    seed = args.seed if args.seed is not None else random.SystemRandom().getrandbits(64)
    rng = random.Random(seed)

    counts = Counter()
    fixed_point_iterations = Counter()
    csv_results = []

    with TemporaryDirectory() as directory, TemporaryFile() as output:
        path = Path(directory).absolute() / DEFAULT_FILE
        command = [args.interpreter, *args.interpreter_args, str(path)]
        for sample in range(1, args.samples + 1):
            initial = "".join(rng.choices(args.alphabet, k=args.length))
            path.write_text(initial, encoding="utf-8", newline="")
            result = find_fixed_point(command, path, output, args.max_iterations)

            if args.verbose:
                print(
                    f"{sample}/{args.samples}: {initial!r} "
                    f"-> {result.status} ({result.iterations} iterations)",
                    flush=True,
                )

            counts[result.status] += 1
            if result.status == "fixed_point":
                fixed_point_iterations[result.iterations] += 1
            if args.csv is not None:
                csv_results.append((sample, initial, result.status, result.iterations))

    if args.csv is not None:
        write_csv(args.csv, seed, csv_results)

    print(f"Seed: {seed}")
    print(f"Samples: {args.samples}")
    print("Convergence status:")
    for status in ("fixed_point", "cycle", "max_iterations"):
        count = counts[status]
        print(f"  {status}: {count} ({count / args.samples:.2%})")
    fixed_point_count = counts["fixed_point"]
    if fixed_point_count > 0:
        print("Fixed point iterations:")
        for iterations, count in sorted(fixed_point_iterations.items()):
            print(f"  {iterations}={count} ({count / fixed_point_count:.2%})")
    return 0


if __name__ == "__main__":
    run_main(main)
