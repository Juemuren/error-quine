#!/usr/bin/env python3
"""
Find a source file whose interpreter output matches its bytes.
"""

import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryFile

from utils import (
    DEFAULT_FILE,
    InterpreterArgs,
    basic_parser,
    copy_from_start,
    find_fixed_point,
    run_main,
)


class Args(InterpreterArgs):
    code: str | None
    max_iterations: int
    output: str
    verbose: bool


def parse_args() -> Args:
    parser = basic_parser(__doc__)
    parser.add_argument(
        "code",
        nargs="?",
        metavar="CODE",
        help="initial source (read from a pipe or redirection if omitted)",
    )
    parser.add_argument(
        "-n",
        "--max-iterations",
        type=int,
        default=100,
        metavar="N",
        help="maximum number of iterations",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=DEFAULT_FILE,
        metavar="FILE",
        help="file to iterate on and overwrite",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="show output from each iteration",
    )
    args = Args()
    parser.parse_args(namespace=args)

    if args.max_iterations < 0:
        parser.error("--max-iterations must be non-negative")
    if args.code is None and sys.stdin.isatty():
        parser.error("provide CODE or redirect stdin")
    return args


def main() -> int:
    args = parse_args()
    path = Path(args.output)
    command = [args.interpreter, *args.interpreter_args, args.output]

    with TemporaryFile(dir=path.parent) as output:
        if args.code is None:
            # Stdin can be redirected from the output file itself.
            shutil.copyfileobj(sys.stdin.buffer, output)
            with path.open("wb") as source:
                copy_from_start(output, source)
        else:
            path.write_bytes(os.fsencode(args.code))
        result = find_fixed_point(
            command,
            path,
            output,
            args.max_iterations,
            args.verbose,
        )

    if result.status == "fixed_point":
        print(f"Fixed point found after {result.iterations} iterations.")
        return 0
    if result.status == "cycle":
        print("Cycle detected.")
    else:
        print("Maximum iterations reached.")
    return 1


if __name__ == "__main__":
    run_main(main)
