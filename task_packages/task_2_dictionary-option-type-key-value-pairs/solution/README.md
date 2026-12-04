# Reference Solution

Implemented `KeyValueType` in `src/click/types.py`.

Features:
- Parses comma-separated key=value pairs into a Python dictionary.
- Supports optional per-key parameter type conversion.
- Rejects malformed pairs and empty keys.
- Detects duplicate dictionary keys.
- Supports integration with Click options.
- Exports KeyValueType through `click.__init__`.

The reference implementation is provided in `key_value_type.patch`.

To apply the reference solution, run `solve.sh`.
