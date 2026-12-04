# Human‑readable size option type

## Repository

- Repository: Click
- Version: 8.5.1
- Base commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- License: BSD-3-Clause

## Task Description

Add a new parameter type that parses human‑readable size strings (e.g., '10K', '5MiB') into integer byte values, supporting decimal and binary suffixes.

## Requirements

1. Implement HumanSize click.ParamType subclass with parsing logic
2. Register it as click.types.HumanSize for use in options
3. Provide clear BadParameter error messages for invalid inputs

## Expected Behavior

Option using HumanSize returns integer bytes; invalid strings raise BadParameter.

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
