# Built‑in Regex option type

## Repository

- Repository: Click
- Version: 8.5.1
- Base commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- License: BSD-3-Clause

## Task Description

Introduce a built‑in RegexParamType that validates option values against a regular expression, raising a clear error on mismatch.

## Requirements

1. Add RegexParamType subclass of ParamType
2. Compile pattern on initialization
3. Integrate with option parsing to raise BadParameter on failure

## Expected Behavior

Option with type=Regex('^\d+$') accepts only digit strings, otherwise fails with BadParameter.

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
