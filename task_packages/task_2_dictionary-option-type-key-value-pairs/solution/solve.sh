#!/bin/bash
set -euo pipefail

cd /workspace

echo "Applying KeyValueType reference solution..."

git apply /solution/key_value_type.patch

echo "KeyValueType reference solution applied successfully."