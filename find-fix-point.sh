#!/usr/bin/env bash

export PYTHON_COLORS=1

max_iterations=100

printf '  x\n' > file.py

declare -A seen
i=0

while (( i < max_iterations )); do
    hash=$(sha256sum file.py | cut -d' ' -f1)
    if [[ ${seen[$hash]+yes} ]]; then
        echo "Cycle detected."
        exit 1
    fi
    seen[$hash]=1

    python file.py > next.py 2>&1
    if cmp -s file.py next.py; then
        echo "Fixed point found after $i iterations."
        break
    fi
    mv next.py file.py
    ((i++))
done

if (( i == max_iterations )); then
    echo "Maximum iterations reached."
    exit 1
fi