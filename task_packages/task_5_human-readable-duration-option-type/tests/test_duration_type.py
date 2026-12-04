
from datetime import timedelta

import click
import pytest
from click.testing import CliRunner


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("45s", timedelta(seconds=45)),
        ("30m", timedelta(minutes=30)),
        ("2h", timedelta(hours=2)),
        ("1d", timedelta(days=1)),
        ("1h30m", timedelta(hours=1, minutes=30)),
        ("2d4h30m", timedelta(days=2, hours=4, minutes=30)),
        ("1.5h", timedelta(hours=1.5)),
        ("1H30M", timedelta(hours=1, minutes=30)),
        ("0s", timedelta(0)),
    ],
)
def test_duration_conversion(value, expected):
    duration_type = click.DurationParamType()
    assert duration_type.convert(value, None, None) == expected


@pytest.mark.parametrize(
    "value",
    ["", "abc", "10", "-5s", "1x", "1habc", "1h1h", "1.2.3s"],
)
def test_invalid_duration(value):
    duration_type = click.DurationParamType()

    with pytest.raises(click.BadParameter):
        duration_type.convert(value, None, None)


def test_timedelta_value_is_returned_unchanged():
    value = timedelta(minutes=5)
    duration_type = click.DurationParamType()

    assert duration_type.convert(value, None, None) is value


def test_duration_cli_option():
    @click.command()
    @click.option("--timeout", type=click.DurationParamType())
    def cli(timeout):
        click.echo(str(timeout))

    result = CliRunner().invoke(cli, ["--timeout", "1h30m"])

    assert result.exit_code == 0
    assert result.output.strip() == "1:30:00"


def test_timedelta_type_registration():
    @click.command()
    @click.option("--timeout", type=timedelta)
    def cli(timeout):
        click.echo(str(timeout))

    result = CliRunner().invoke(cli, ["--timeout", "45s"])

    assert result.exit_code == 0
    assert result.output.strip() == "0:00:45"


def test_timedelta_default_type_inference():
    @click.command()
    @click.option("--timeout", default=timedelta(minutes=5))
    def cli(timeout):
        click.echo(str(timeout))

    result = CliRunner().invoke(cli, [])

    assert result.exit_code == 0
    assert result.output.strip() == "0:05:00"


def test_duration_help_format():
    @click.command()
    @click.option("--timeout", type=click.DurationParamType())
    def cli(timeout):
        pass

    result = CliRunner().invoke(cli, ["--help"])

    assert result.exit_code == 0
    assert "DURATION (e.g. 1d2h30m45s)" in result.output
