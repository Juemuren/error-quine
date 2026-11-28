#!/usr/bin/env bash

export PYTHON_COLORS=1

usage() {
    printf 'Usage: bash compare-result.sh [FILE]\n'
}

if (( $# == 1 )) && [[ $1 == -h || $1 == --help ]]; then
    usage
    exit 0
fi

if (( $# > 1 )); then
    usage >&2
    exit 2
fi

file=${1-file.py}

printf '%s\n' "--- cat $file ---"
cat -- "$file" || exit 1
printf '\n'

printf '%s\n' "--- python $file ---"
python -- "$file"
printf '\n'

echo "--- Are they exactly equal byte by byte? ---"
if cmp -- "$file" <(python -- "$file" 2>&1); then
    echo "Yes"
else
    echo "No"
fi
