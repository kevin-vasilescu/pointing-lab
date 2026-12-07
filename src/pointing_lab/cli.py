"""Typer CLI for pointing-lab."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from .analysis import analyze_paths
from .config import Config
from .fitts import fitts_id, predict_mt
from .io import load_trials
from .klm import klm_compare, klm_time
from .sample_data import generate_sample
from .validation import validate_trials

app = typer.Typer(help="Fitts' law pointing experiment and ISO 9241-9 analysis.")


@app.command()
def analyze(
    paths: list[Path] = typer.Argument(..., help="CSV files or directories"),
    formulation: str = typer.Option("shannon", "--formulation"),
    ew_coefficient: float = typer.Option(4.133, "--ew-coefficient"),
    confidence: float = typer.Option(0.95, "--confidence"),
    outlier_factor: Optional[float] = typer.Option(2.0, "--outlier-factor"),
    no_outlier_filter: bool = typer.Option(False, "--no-outlier-filter"),
    max_mt_ms: float = typer.Option(10000.0, "--max-mt-ms"),
    min_trials: int = typer.Option(3, "--min-trials"),
    compare: Optional[str] = typer.Option(None, "--compare"),
    fmt: str = typer.Option("md", "--format"),
    out: Optional[Path] = typer.Option(None, "--out"),
) -> None:
    """Analyze one or more trial CSV files or directories."""
    try:
        cfg = Config(
            formulation=formulation,
            ew_coefficient=ew_coefficient,
            confidence=confidence,
            outlier_factor=None if no_outlier_filter else outlier_factor,
            max_mt_ms=max_mt_ms,
            min_trials=min_trials,
            compare=tuple(compare.split(",")) if compare else None,
        )
    except ValueError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2)
    try:
        result = analyze_paths([str(p) for p in paths], cfg)
    except (ValueError, FileNotFoundError) as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(1)
    k = result.kpis()
    typer.echo(
        f"{k['participants']} participants, {len(result.devices)} devices. "
        f"Mean throughput: {k['best_device']} {k['best_tp']:.2f} bits/s."
    )
    typer.echo("")
    typer.echo(result.devices.to_string(index=False))
    typer.echo("")
    typer.echo(result.conditions.to_string(index=False))
    typer.echo("")
    typer.echo(result.regression.to_string(index=False))
    if result.comparisons is not None:
        typer.echo("")
        typer.echo(result.comparisons.to_string(index=False))
    for w in result.warnings:
        typer.echo(f"warning: {w}", err=True)
    if out:
        report = result.to_markdown() if fmt == "md" else result.to_json()
        out.write_text(report, encoding="utf-8")
        typer.echo(f"report written to {out}")


@app.command()
def predict(
    amplitude: float = typer.Option(..., "--amplitude"),
    width: float = typer.Option(..., "--width"),
    a: float = typer.Option(..., "--a"),
    b: float = typer.Option(..., "--b"),
    formulation: str = typer.Option("shannon", "--formulation"),
) -> None:
    """Predict movement time from a Fitts regression."""
    try:
        id_bits = fitts_id(amplitude, width, formulation)
    except ValueError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2)
    mt = predict_mt(a, b, id_bits)
    typer.echo(f"ID: {id_bits:.6f} bits")
    typer.echo(f"predicted MT: {mt:.6f} s ({mt * 1000:.1f} ms)")
    typer.echo(f"ID/MT: {id_bits / mt:.6f} bits/s" if mt > 0 else "ID/MT: n/a")


@app.command()
def klm(
    sequence: str = typer.Argument(..., help="KLM sequence"),
    compare: Optional[str] = typer.Option(None, "--compare"),
    time_overrides: list[str] = typer.Option([], "--time"),
    fmt: str = typer.Option("md", "--format"),
) -> None:
    """Estimate task time with the Keystroke-Level Model."""
    overrides: dict[str, float] = {}
    for t in time_overrides:
        try:
            op, val = t.split("=")
            overrides[op.strip()] = float(val)
        except ValueError:
            typer.echo(f"error: invalid --time override: {t!r}", err=True)
            raise typer.Exit(2)
    try:
        if compare:
            res = klm_compare(sequence, compare, overrides)
            typer.echo(f"A total: {res['a']['total']:.6f} s")
            typer.echo(f"B total: {res['b']['total']:.6f} s")
            typer.echo(f"delta: {res['delta']:+.6f} s")
            if res["percent_change"] is not None:
                typer.echo(f"percent change: {res['percent_change']:+.2f}%")
        else:
            res = klm_time(sequence, overrides)
            typer.echo(f"total: {res['total']:.6f} s")
            for op, info in res["operators"].items():
                typer.echo(
                    f"  {op}: count={info['count']} time={info['time']:.6f}s "
                    f"share={info['share']:.4f}"
                )
            typer.echo(
                f"  mental={res['categories']['mental']:.6f}s "
                f"physical={res['categories']['physical']:.6f}s "
                f"system={res['categories']['system']:.6f}s"
            )
    except ValueError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2)


@app.command()
def validate(paths: list[Path] = typer.Argument(..., help="CSV files or directories")) -> None:
    """Validate trial CSV files and print problems."""
    try:
        df = load_trials([str(p) for p in paths])
    except (ValueError, FileNotFoundError) as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(1)
    problems = validate_trials(df)
    if problems:
        for p in problems:
            typer.echo(p, err=True)
        raise typer.Exit(1)
    typer.echo("all trials valid")


@app.command()
def sample(
    participants: int = typer.Option(12, "--participants"),
    blocks: int = typer.Option(3, "--blocks"),
    seed: int = typer.Option(42, "--seed"),
    out: Path = typer.Option(..., "--out"),
) -> None:
    """Generate deterministic synthetic sample data."""
    try:
        generate_sample(participants, blocks, seed, out)
    except ValueError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2)
    typer.echo(f"sample data written to {out}")


@app.command()
def version() -> None:
    """Print the package version."""
    from . import __version__

    typer.echo(f"pointlab {__version__}")


if __name__ == "__main__":
    app()
