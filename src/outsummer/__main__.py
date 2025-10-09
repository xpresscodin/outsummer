"""Module entry point for running Outsummer as ``python -m outsummer``.

This small wrapper allows packaging tools such as PyInstaller to locate a
concrete entry point when creating a standalone executable.
"""

from __future__ import annotations

from .cli import app


def main() -> None:
    """Execute the Typer CLI application."""

    app(prog_name="outsummer")


if __name__ == "__main__":
    main()
