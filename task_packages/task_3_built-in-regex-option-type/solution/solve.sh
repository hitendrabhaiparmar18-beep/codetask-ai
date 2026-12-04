
#!/bin/bash
set -euo pipefail

cd /workspace

echo "Applying RegexParamType reference solution..."
git apply /solution/regex_param_type.patch

echo "Reference solution applied successfully."
