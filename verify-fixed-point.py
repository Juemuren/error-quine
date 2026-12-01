#!/usr/bin/env python3
"""
Check whether a source file matches its interpreter output.
"""

import shutil
from pathlib import Path
from tempfile import TemporaryFile

from utils import (
    DEFAULT_FILE,
    InterpreterArgs,
    basic_parser,
    identical,
    run_interpreter,
    run_main,
    show_bytes,
)


class Args(InterpreterArgs):
    file: str


def parse_args() -> Args:
    parser = basic_parser(__doc__)
    parser.add_argument(
        "file",
        nargs="?",
        default=DEFAULT_FILE,
        metavar="FILE",
        help="source file to verify",
    )
    args = Args()
    parser.parse_args(namespace=args)
    return args


def main() -> int:
    args = parse_args()
    path = Path(args.file)
    command = [args.interpreter, *args.interpreter_args, args.file]

    with TemporaryFile() as source, TemporaryFile() as output:
        with path.open("rb") as original:
            shutil.copyfileobj(original, source)

        print(f"--- Source: {args.file} ---", flush=True)
        show_bytes(source)

        print(f"--- Output: {' '.join(command)} ---", flush=True)
        run_interpreter(command, output)
        show_bytes(output)

        print("--- Are they byte-for-byte identical? ---")
        matches = identical(source, output)
        print("Yes" if matches else "No")
        return 0 if matches else 1


if __name__ == "__main__":
    run_main(main)
