
import re
import click
import pytest
from click.testing import CliRunner


def test_regex_accepts_digits():
    assert click.Regex(r"^\d+$").convert("123", None, None) == "123"


def test_regex_rejects_letters():
    with pytest.raises(click.BadParameter, match="does not match"):
        click.Regex(r"^\d+$").convert("abc", None, None)


def test_regex_requires_full_match():
    with pytest.raises(click.BadParameter):
        click.Regex(r"\d+").convert("abc123xyz", None, None)


def test_invalid_pattern_raises_error():
    with pytest.raises(re.error):
        click.Regex("[")


def test_regex_cli_option():
    @click.command()
    @click.option("--code", type=click.Regex(r"^\d+$"))
    def cli(code):
        click.echo(code)

    runner = CliRunner()
    assert runner.invoke(cli, ["--code", "123"]).exit_code == 0
    assert runner.invoke(cli, ["--code", "abc"]).exit_code == 2
