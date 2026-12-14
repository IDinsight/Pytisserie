"""The installed pytisserie package."""

# Standard Library
import sys

from importlib.metadata import version
from pathlib import Path

# Package Library
import pytisserie

# The repo root, two levels above this file's folder (tests/pytisserie/).
_REPO_ROOT = Path(__file__).absolute().parents[2]


def test_package_loads_from_the_installed_tree_not_src() -> None:
    """The tests use the installed package, not the source tree.

    Given the strict editable install, which exposes only the files a wheel contains,
    when the tests import pytisserie,
    then the module comes from the installed tree, and src/ is not on sys.path.
    """

    src_dir = _REPO_ROOT / "src"
    # Not resolved: the strict editable tree links each file back to src/, so
    # resolving symlinks would always point there.
    package_file = Path(pytisserie.__file__).absolute()
    path_entries = {Path(entry).absolute() for entry in sys.path if entry}

    assert not package_file.is_relative_to(src_dir)
    assert src_dir not in path_entries


def test_version_attribute_is_the_installed_distribution_version() -> None:
    """pytisserie.__version__ is the installed distribution's version.

    Given pytisserie installed from this project,
    when its __version__ is read,
    then it equals the version in the installed distribution's metadata.
    """

    assert pytisserie.__version__ == version("pytisserie")
