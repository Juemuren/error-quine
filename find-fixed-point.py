import hashlib
import os
import shutil
import sys
from io import BufferedRandom, BufferedReader
from pathlib import Path
from tempfile import TemporaryFile
from typing import BinaryIO

from utils import (
    DEFAULT_FILE,
    InterpreterArgs,
    copy_from_start,
    identical,
    interpreter_parser,
    run_interpreter,
    run_main,
    show_bytes,
)


def fingerprint(source: BufferedReader | BufferedRandom) -> bytes:
    source.seek(0)
    return hashlib.file_digest(source, "sha256").digest()


def replace_and_fingerprint(path: Path, data: BinaryIO) -> bytes:
    with path.open("w+b") as source:
        copy_from_start(data, source)
        return fingerprint(source)


def matches_source(path: Path, output: BinaryIO) -> bool:
    with path.open("rb") as source:
        return identical(source, output)


def find_fixed_point(
    command: list[str],
    path: Path,
    output: BinaryIO,
    limit: int,
    verbose: bool,
) -> int:
    with path.open("rb") as source:
        seen = {fingerprint(source)}

    for iteration in range(1, limit + 1):
        output.seek(0)
        output.truncate()
        run_interpreter(command, output)

        if verbose:
            print(f"--- Iteration {iteration} ---", flush=True)
            show_bytes(output)

        if matches_source(path, output):
            print(f"Fixed point found after {iteration} iterations.")
            return 0

        digest = replace_and_fingerprint(path, output)
        if digest in seen:
            print("Cycle detected.")
            return 1
        seen.add(digest)

    print("Maximum iterations reached.")
    return 1


class Args(InterpreterArgs):
    code: str | None
    max_iterations: int
    output: str
    verbose: bool


def parse_args() -> Args:
    parser = interpreter_parser(
        "Find a source file whose interpreter output matches its bytes."
    )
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
        return find_fixed_point(
            command,
            path,
            output,
            args.max_iterations,
            args.verbose,
        )


if __name__ == "__main__":
    run_main(main)
