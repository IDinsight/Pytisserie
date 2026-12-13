"""The pytisserie command."""

# Standard Library
import argparse

# Package Library
from pytisserie import __version__


def main() -> None:
    """Run the pytisserie command.

    With no arguments it prints its help. --version prints the installed version.
    """

    # The name is fixed so that help and usage read the same whether the command runs
    # as a console script, through uvx or as python -m pytisserie.
    parser = argparse.ArgumentParser(prog="pytisserie")
    parser.add_argument(
        "--version", action="version", version=f"pytisserie {__version__}"
    )
    parser.parse_args()
    parser.print_help()
