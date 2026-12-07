"""CLI tests via Typer's CliRunner."""

from pathlib import Path

from typer.testing import CliRunner

from pointing_lab.cli import app

runner = CliRunner()


def test_predict() -> None:
    result = runner.invoke(
        app,
        ["predict", "--amplitude", "224", "--width", "32", "--a", "0.2", "--b", "0.1"],
    )
    assert result.exit_code == 0
    assert "ID: 3.000000" in result.output
    assert "0.500000 s" in result.output


def test_klm() -> None:
    result = runner.invoke(app, ["klm", "M 4K P 2B"])
    assert result.exit_code == 0
    assert "3.770000 s" in result.output


def test_klm_compare() -> None:
    result = runner.invoke(
        app,
        ["klm", "M 2K", "--compare", "M P 2B M P 2B"],
    )
    assert result.exit_code == 0
    assert "+3.390000 s" in result.output


def test_analyze(small_fixture: Path) -> None:
    result = runner.invoke(app, ["analyze", str(small_fixture)])
    assert result.exit_code == 0
    assert "3.84" in result.output
    assert "2.02" in result.output


def test_validate(small_fixture: Path) -> None:
    result = runner.invoke(app, ["validate", str(small_fixture)])
    assert result.exit_code == 0
    assert "all trials valid" in result.output


def test_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output
