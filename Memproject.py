from __future__ import annotations

import argparse

from cli_app import run_cli
from memory_gui import run_gui


def main() -> None:
    parser = argparse.ArgumentParser(description="Segmented memory allocation simulator.")
    parser.add_argument("--cli", action="store_true", help="Run the original console interface.")
    args = parser.parse_args()

    if args.cli:
        run_cli()
    else:
        run_gui()


if __name__ == "__main__":
    main()
