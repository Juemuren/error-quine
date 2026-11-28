#!/usr/bin/env bash

export PYTHON_COLORS=1

echo "--- cat file.py ---"
cat file.py
echo ""

echo "--- python file.py ---"
python file.py
echo ""

echo "--- Are they exactly equal byte by byte? ---"
if cmp file.py <(python file.py 2>&1); then
    echo "Yes"
else
    echo "No"
fi