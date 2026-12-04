#!/bin/bash
set -uo pipefail

mkdir -p /logs/verifier
cd /workspace

export PYTHONPATH=/workspace/src

echo "Running DurationParamType feature tests..."
python -m pytest -q /tests/test_duration_type.py
FEATURE_STATUS=$?

echo "Running Click type regression tests..."
python -m pytest -q /workspace/tests/test_types
REGRESSION_STATUS=$?

if [ "$FEATURE_STATUS" -eq 0 ] && [ "$REGRESSION_STATUS" -eq 0 ]; then
    echo "1.0" > /logs/verifier/reward.txt
else
    echo "0.0" > /logs/verifier/reward.txt
fi

echo "Feature test status: $FEATURE_STATUS"
echo "Regression test status: $REGRESSION_STATUS"
echo "Final reward:"
cat /logs/verifier/reward.txt
