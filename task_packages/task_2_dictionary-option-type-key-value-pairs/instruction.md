# Dictionary option type (key=value pairs)

## Repository

- Repository: Click
- Version: 8.5.1
- Base commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- License: BSD-3-Clause

## Task Description

Introduce a new parameter type that parses option strings of the form key=value into a Python dict, supporting optional per-key type conversion.

## Requirements

1. Add KeyValueType class in src/click/types.py
2. Integrate with click.Option to accept type=KeyValueType
3. Provide clear error messages for malformed pairs

## Expected Behavior

Option values are returned as a dict of parsed key/value entries.

## Implementation Instructions

1. Inspect the existing repository before making changes.
2. Implement the requested new feature.
3. Preserve existing behavior and backward compatibility.
4. Add automated tests for the new feature.
5. Ensure existing regression tests continue to pass.
6. Do not modify unrelated functionality.
7. Do not introduce malicious code, credentials, or external network dependencies.

## Validation

Run the repository's existing pytest suite and the new feature tests.

The implementation must satisfy all requirements above.
