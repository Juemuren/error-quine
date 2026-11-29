import shutil
import sys
from pathlib import Path
from tempfile import TemporaryFile

from utils import (
    DEFAULT_FILE,
    InterpreterArgs,
    identical,
    interpreter_parser,
    run_interpreter,
    run_main,
)


class Args(InterpreterArgs):
    file: str


def parse_args() -> Args:
    parser = interpreter_parser(
        "Check whether a source file matches its interpreter output."
    )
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
        source.seek(0)
        shutil.copyfileobj(source, sys.stdout.buffer)
        sys.stdout.buffer.write(b"\n")

        print(f"--- Interpreter: {args.interpreter} ---", flush=True)
        run_interpreter(command, output)
        output.seek(0)
        shutil.copyfileobj(output, sys.stdout.buffer)
        sys.stdout.buffer.write(b"\n")

        print("--- Are they byte-for-byte identical? ---")
        matches = identical(source, output)
        print("Yes" if matches else "No")
        return 0 if matches else 1


if __name__ == "__main__":
    run_main(main)
