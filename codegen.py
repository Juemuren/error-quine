import argparse
import json
import subprocess
import sys
from collections.abc import Callable
from functools import partial

PLACEHOLDER = "{{}}"
DEFAULT_SEED = "Hello, World!"
DEFAULT_TEMPLATE = f"print({PLACEHOLDER})"


def escape_by_quote(text: str) -> str:
    return (
        json.dumps(text, ensure_ascii=False)
        .encode("utf-8", "backslashreplace")
        .decode("utf-8")
    )


def escape_with_command(command: str, text: str) -> str:
    result = subprocess.run(
        [command],
        input=text.encode("utf-8"),
        stdout=subprocess.PIPE,
        check=True,
    )
    return result.stdout.decode("utf-8")


def generate(
    depth: int,
    seed: str,
    template: str,
    escaper: Callable[[str], str],
) -> str:
    program = seed
    for _ in range(depth):
        program = template.replace(PLACEHOLDER, escaper(program))
    return program


class Args(argparse.Namespace):
    depth: int
    seed: str
    template: str
    escaper: str | None


def parse_args() -> Args:
    parser = argparse.ArgumentParser(
        description="按模板生成嵌套程序。",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "depth",
        type=int,
        help="嵌套层数（非负整数）",
    )
    parser.add_argument(
        "--seed",
        default=DEFAULT_SEED,
        help="初始文本",
    )
    parser.add_argument(
        "--template",
        default=DEFAULT_TEMPLATE,
        help=f"嵌套模板，用 {PLACEHOLDER} 表示已有的文本",
    )
    parser.add_argument(
        "--escaper",
        metavar="PROGRAM",
        help=(
            f"转义器，用于 {PLACEHOLDER} 中的文本"
            "（省略时按照 JSON 规则进行转义）"
        ),
    )
    args = Args()
    parser.parse_args(namespace=args)
    if args.depth < 0:
        parser.error("depth 必须是非负整数")
    if PLACEHOLDER not in args.template:
        parser.error(f"template 必须包含 {PLACEHOLDER}")
    return args


def main() -> None:
    args = parse_args()
    escaper = (
        escape_by_quote
        if args.escaper is None
        else partial(escape_with_command, args.escaper)
    )

    try:
        program = generate(args.depth, args.seed, args.template, escaper)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"{sys.argv[0]}: {error}", file=sys.stderr)
        sys.exit(2)
    sys.stdout.write(program)


if __name__ == "__main__":
    main()
