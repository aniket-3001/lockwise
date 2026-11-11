"""Command line entry point (stub in M0)."""

from __future__ import annotations

import typer

from lockwise import PARSER_GRAMMAR_MAJOR, __version__

app = typer.Typer(
    help="Measured consequence reports for PostgreSQL migrations.", no_args_is_help=True
)


@app.command()
def version() -> None:
    """Show the tool version and parser grammar. Example: lockwise version"""
    typer.echo(f"lockwise {__version__} (parser grammar: PostgreSQL {PARSER_GRAMMAR_MAJOR})")


@app.command()
def doctor() -> None:
    """Check the environment. Example: lockwise doctor"""
    import importlib.util

    ok = importlib.util.find_spec("pgparse") is not None
    typer.echo(f"parser binding (pgparse): {'ok' if ok else 'MISSING'}")
    raise typer.Exit(0 if ok else 4)
