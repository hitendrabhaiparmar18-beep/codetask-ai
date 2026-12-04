import click
import pytest

from click.testing import CliRunner


def test_basic_key_value_parsing():
    result = click.KeyValueType().convert(
        "name=Nikunj,city=Bhavnagar", None, None
    )
    assert result == {
        "name": "Nikunj",
        "city": "Bhavnagar",
    }


def test_per_key_type_conversion():
    param_type = click.KeyValueType(
        types={
            "age": click.INT,
            "active": click.BOOL,
        }
    )

    result = param_type.convert(
        "name=Nikunj,age=18,active=true", None, None
    )

    assert result == {
        "name": "Nikunj",
        "age": 18,
        "active": True,
    }


def test_invalid_pair():
    with pytest.raises(click.BadParameter):
        click.KeyValueType().convert("name", None, None)


def test_duplicate_keys():
    with pytest.raises(click.BadParameter):
        click.KeyValueType().convert("name=A,name=B", None, None)


def test_empty_key():
    with pytest.raises(click.BadParameter):
        click.KeyValueType().convert("=Nikunj", None, None)


def test_cli_option_integration():
    @click.command()
    @click.option("--config", type=click.KeyValueType())
    def cli(config):
        click.echo(config)

    runner = CliRunner()
    result = runner.invoke(cli, ["--config", "name=Nikunj,city=Bhavnagar"])

    assert result.exit_code == 0
    assert "Nikunj" in result.output
    assert "Bhavnagar" in result.output