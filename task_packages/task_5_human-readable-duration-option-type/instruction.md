# Human‑readable duration option type

## Repository

- Repository: Click
- Version: 8.5.1
- Base commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- License: BSD-3-Clause

## Task Description

Introduce a Duration parameter type that converts human‑readable strings (e.g., '1h30m', '45s') into datetime.timedelta objects for use with options and arguments.

## Requirements

1. Add a DurationParamType class handling seconds, minutes, hours, days
2. Integrate the type into click.core for automatic registration
3. Update help formatting to display accepted pattern

## Expected Behavior

Option values are returned as timedelta; invalid formats raise BadParameter.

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
