#!/usr/bin/env bash

export PYTHON_COLORS=1
export FORCE_COLOR=1

interpreter=
interpreter_args=()
file='file'

usage() {
    cat <<HELP
Usage: bash verify-result.sh -e INTERPRETER [--] [FILE]
  FILE                       Source file to verify (default: ${file})
  -e, --interpreter COMMAND  Interpreter executable (required)
  -a, --interpreter-arg ARG  Argument before the source file (repeatable)
  -h, --help                 Show this help
HELP
}

argument_error() {
    printf '%s\n' "$1" >&2
    usage >&2
    exit 2
}

while (( $# )); do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        -e|--interpreter|-a|--interpreter-arg)
            (( $# >= 2 )) || argument_error "Missing value for $1."
            case "$1" in
                -e|--interpreter) interpreter=$2 ;;
                -a|--interpreter-arg) interpreter_args+=("$2") ;;
            esac
            shift 2
            continue
            ;;
        --)
            shift
            (( $# <= 1 )) || argument_error "Specify one FILE argument."
            (( $# )) || break
            ;;
        -*) argument_error "Unknown option: $1." ;;
    esac
    file=$1
    shift
done

[[ -n $interpreter ]] || argument_error "Specify an interpreter with --interpreter."
type -P -- "$interpreter" >/dev/null ||
    argument_error "Interpreter executable not found: $interpreter."
[[ -n $file && $file != */ && ! -d $file ]] ||
    argument_error "FILE must be a file path."
[[ $file != -* ]] || file=./$file

printf '%s\n' "--- cat $file ---"
cat -- "$file" || exit 1
printf '\n'

printf '%s' '---'
printf ' %q' "$interpreter" "${interpreter_args[@]}" "$file"
printf ' %s\n' '---'
"$interpreter" "${interpreter_args[@]}" "$file"
printf '\n'

echo "--- Are they byte-for-byte identical? ---"
if cmp -s -- "$file" <("$interpreter" "${interpreter_args[@]}" "$file" 2>&1); then
    echo "Yes"
else
    echo "No"
fi
