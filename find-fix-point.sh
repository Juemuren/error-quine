#!/usr/bin/env bash

export PYTHON_COLORS=1

initial='print("Hello, World!")'
max_iterations=100
output=file.py
verbose=0

usage() {
    cat <<HELP
Usage: bash find-fix-point.sh [options]
  -i, --initial CODE         Initial Python source (default: "${initial}")
  -n, --max-iterations N     Iteration limit from 0 to 2147483647 (default: ${max_iterations})
  -o, --output FILE          File to iterate on and overwrite (default: ${output})
  -v, --verbose              Show iteration output before convergence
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
        -v|--verbose) verbose=1; shift ;;
        -i|--initial|-n|--max-iterations|-o|--output)
            (( $# >= 2 )) || argument_error "Missing value for $1."
            case "$1" in
                -i|--initial) initial=$2 ;;
                -n|--max-iterations) max_iterations=$2 ;;
                -o|--output) output=$2 ;;
            esac
            shift 2
            ;;
        *) argument_error "Unknown argument: $1." ;;
    esac
done

if [[ ! $max_iterations =~ ^0*([0-9]{1,10})$ ]] ||
   (( 10#${BASH_REMATCH[1]} > 2147483647 )); then
    argument_error "Iteration limit must be a decimal integer from 0 to 2147483647."
fi
max_iterations=$((10#${BASH_REMATCH[1]}))
[[ -n $output && $output != */ && ! -d $output ]] ||
    argument_error "Output must be a file path."

output_dir=.
if [[ $output == */* ]]; then
    output_dir=${output%/*}/
fi
next=$(mktemp -- "$output_dir/.find-fix-point.XXXXXXXX") || exit 1
trap 'rm -f -- "$next"' EXIT

printf '%s' "$initial" > "$output" || exit 1

declare -A seen
i=0

while :; do
    hash=$(sha256sum < "$output") || exit 1
    hash=${hash%% *}
    if [[ ${seen[$hash]+yes} ]]; then
        echo "Cycle detected."
        exit 1
    fi
    seen[$hash]=1

    python -- "$output" > "$next" 2>&1
    if cmp -s -- "$output" "$next"; then
        echo "Fixed point found after $i iterations."
        exit 0
    fi
    if (( i == max_iterations )); then
        echo "Maximum iterations reached."
        exit 1
    fi
    if (( verbose )); then
        printf '%s\n' "--- Iteration $((i + 1)) ---"
        cat -- "$next" || exit 1
        printf '\n'
    fi
    cat -- "$next" > "$output" || exit 1
    ((i++))
done
