#!/bin/bash
set -euo pipefail

cd /workspace

echo "Applying HumanSize reference solution..."
git apply /solution/human_size.patch
echo "HumanSize reference solution applied successfully."
