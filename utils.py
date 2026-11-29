import argparse
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import BinaryIO, NoReturn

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


def interpreter_parser(description: str) -> argparse.ArgumentParser:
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


def run_interpreter(command: list[str], output: BinaryIO) -> None:
    subprocess.run(
        command,
        env=INTERPRETER_ENV,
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


def run_main(main: Callable[[], int]) -> NoReturn:
    try:
        status = main()
    except OSError as error:
        sys.exit(f"{Path(sys.argv[0]).name}: {error}")
    sys.exit(status)
