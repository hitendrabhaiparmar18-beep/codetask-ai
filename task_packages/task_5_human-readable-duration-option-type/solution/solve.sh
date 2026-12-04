#!/bin/bash
set -euo pipefail

cd /workspace
echo "Applying DurationParamType reference solution..."
git apply /solution/duration_param_type.patch
echo "DurationParamType reference solution applied successfully."
