# Feature and Regression Tests

## Feature Tests

Run:
`pytest -q tests/test_key_value_type.py`

The feature tests cover:
- Basic key-value parsing.
- Per-key integer and boolean conversion.
- Invalid pair handling.
- Duplicate key handling.
- Empty key handling.
- Click CLI option integration.

## Regression Tests

Run:
`pytest -q tests/test_types`

These tests verify that existing Click parameter types continue to work.

Test manifests:
- `fail_to_pass.json`: New feature tests.
- `pass_to_pass.json`: Existing type regression tests.
