import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from io import BufferedRandom, BufferedReader
from pathlib import Path
from typing import BinaryIO, Literal, NoReturn

DEFAULT_FILE = "file"
DEFAULT_INTERPRETER = "python"
INTERPRETER_ENV = {
    **os.environ,
    "PYTHON_COLORS": "1",
    "FORCE_COLOR": "1",
}


class InterpreterArgs(argparse.Namespace):
    interpreter: str
    interpreter_args: list[str]


def basic_parser(description: str | None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=description,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        allow_abbrev=False,
    )
    parser.add_argument(
        "-e",
        "--interpreter",
        default=DEFAULT_INTERPRETER,
        metavar="COMMAND",
        help="interpreter executable",
    )
    parser.add_argument(
        "-a",
        "--interpreter-arg",
        dest="interpreter_args",
        action="append",
        default=[],
        metavar="ARG",
        help="argument before the source file (repeatable)",
    )
    return parser


def run_interpreter(
    command: list[str],
    output: BinaryIO,
    *,
    cwd: Path | None = None,
) -> None:
    subprocess.run(
        command,
        env=INTERPRETER_ENV,
        cwd=cwd,
        stdout=output,
        stderr=subprocess.STDOUT,
        check=False,
    )


def copy_from_start(source: BinaryIO, destination: BinaryIO) -> None:
    source.seek(0)
    shutil.copyfileobj(source, destination)


def show_bytes(data: BinaryIO) -> None:
    copy_from_start(data, sys.stdout.buffer)
    sys.stdout.buffer.write(b"\n")


def identical(source: BinaryIO, output: BinaryIO) -> bool:
    source.seek(0)
    output.seek(0)
    while chunk := source.read(64 * 1024):
        if chunk != output.read(len(chunk)):
            return False
    return output.read(1) == b""


@dataclass(frozen=True)
class SearchResult:
    status: Literal["fixed_point", "cycle", "max_iterations"]
    iterations: int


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
    verbose: bool = False,
) -> SearchResult:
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
            return SearchResult("fixed_point", iteration)

        digest = replace_and_fingerprint(path, output)
        if digest in seen:
            return SearchResult("cycle", iteration)
        seen.add(digest)

    return SearchResult("max_iterations", limit)


def run_main(main: Callable[[], int]) -> NoReturn:
    try:
        status = main()
    except OSError as error:
        sys.exit(f"{Path(sys.argv[0]).name}: {error}")
    sys.exit(status)
