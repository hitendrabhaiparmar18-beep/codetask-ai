import click
import pytest
from click.testing import CliRunner


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("10", 10),
        ("10B", 10),
        ("10K", 10_000),
        ("10KB", 10_000),
        ("5MiB", 5_242_880),
        ("1GB", 1_000_000_000),
        ("1GiB", 1_073_741_824),
        ("1.5MB", 1_500_000),
        ("2.5KiB", 2560),
        (" 10 MB ", 10_000_000),
    ],
)
def test_human_size_conversion(value, expected):
    size_type = click.types.HumanSize()
    assert size_type.convert(value, None, None) == expected


@pytest.mark.parametrize(
    "value",
    [
        "abc",
        "10XB",
        "-5MB",
        "",
        "1.1B",
        "1.2.3MB",
        "10 MB extra",
    ],
)
def test_invalid_human_size(value):
    size_type = click.types.HumanSize()

    with pytest.raises(click.BadParameter):
        size_type.convert(value, None, None)


def test_negative_integer_is_rejected():
    size_type = click.types.HumanSize()

    with pytest.raises(click.BadParameter):
        size_type.convert(-5, None, None)


def test_boolean_is_rejected():
    size_type = click.types.HumanSize()

    with pytest.raises(click.BadParameter):
        size_type.convert(True, None, None)


def test_human_size_cli_option():
    @click.command()
    @click.option("--size", type=click.types.HumanSize())
    def cli(size):
        click.echo(size)

    runner = CliRunner()
    result = runner.invoke(cli, ["--size", "5MiB"])

    assert result.exit_code == 0
    assert result.output.strip() == "5242880"


def test_human_size_cli_invalid_option():
    @click.command()
    @click.option("--size", type=click.types.HumanSize())
    def cli(size):
        click.echo(size)

    runner = CliRunner()
    result = runner.invoke(cli, ["--size", "invalid"])

    assert result.exit_code == 2
    assert "Invalid value" in result.output
