# DurationParamType Reference Solution

The reference patch introduces DurationParamType, a Click parameter type that converts human-readable duration strings into datetime.timedelta objects.

Supported units:
- d: days
- h: hours
- m: minutes
- s: seconds

It supports combined values such as 1h30m and 2d4h30m. Invalid formats and duplicate units raise Click BadParameter errors.

The implementation is exported through the top-level click package and supports automatic type registration for timedelta values. Help output displays the accepted duration pattern.
