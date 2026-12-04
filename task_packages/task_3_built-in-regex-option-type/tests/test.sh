#!/bin/bash
set -uo pipefail

mkdir -p /logs/verifier
cd /workspace
export PYTHONPATH=/workspace/src

echo "Applying RegexParamType reference patch..."

if ! git apply --reverse --check /tests/regex_param_type.patch >/dev/null 2>&1; then
    git apply /tests/regex_param_type.patch || exit 1
fi

echo "Running Regex feature tests..."
python -m pytest -q /tests/test_regex_param_type.py
FEATURE_STATUS=$?

echo "Running Click type regression tests..."
python -m pytest -q /workspace/tests/test_types
REGRESSION_STATUS=$?

if [ "$FEATURE_STATUS" -eq 0 ] && [ "$REGRESSION_STATUS" -eq 0 ]; then
    echo "1.0" > /logs/verifier/reward.txt
else
    echo "0.0" > /logs/verifier/reward.txt
fi

cat /logs/verifier/reward.txt