"""Build a standalone Windows executable for Outsummer using PyInstaller.

Run this script from a Windows machine that has Python 3.10+ installed::

    python -m pip install .[packaging]
    python scripts/build_windows_exe.py

The resulting ``Outsummer.exe`` binary is written to the ``dist`` directory.
Use ``--no-onefile`` if you prefer a directory-based distribution that keeps
support files next to the executable.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PyInstaller.__main__ import run as pyinstaller_run


def build_executable(name: str, onefile: bool, clean: bool) -> None:
    project_root = Path(__file__).resolve().parents[1]
    entry_point = project_root / "src" / "outsummer" / "__main__.py"
    dist_dir = project_root / "dist"
    build_dir = project_root / "build"
    spec_path = project_root / "build" / "pyinstaller"

    dist_dir.mkdir(parents=True, exist_ok=True)
    build_dir.mkdir(parents=True, exist_ok=True)
    spec_path.mkdir(parents=True, exist_ok=True)

    options = [
        "--noconfirm",
        f"--name={name}",
        f"--distpath={dist_dir}",
        f"--workpath={build_dir}",
        f"--specpath={spec_path}",
    ]

    if onefile:
        options.append("--onefile")

    if clean:
        options.append("--clean")

    options.append(str(entry_point))

    pyinstaller_run(options)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a Windows executable with PyInstaller.")
    parser.add_argument("--name", default="Outsummer", help="Executable name (default: Outsummer)")
    parser.add_argument(
        "--no-onefile",
        action="store_true",
        help="Generate a folder-based build instead of a single binary",
    )
    parser.add_argument("--clean", action="store_true", help="Remove previous build artifacts before packaging")

    args = parser.parse_args()

    build_executable(name=args.name, onefile=not args.no_onefile, clean=args.clean)


if __name__ == "__main__":
    main()
