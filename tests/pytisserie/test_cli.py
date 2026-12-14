"""The pytisserie command, run as the installed console script and as python -m."""

# Standard Library
import shutil
import subprocess
import sys
import sysconfig

from importlib.metadata import version
from pathlib import Path

# Third Party Library
import pytest

# The ways a user runs the command: the console script the package installs, and the
# package's __main__ module.
_ROUTES = ("console script", "python -m")


def _command(route: str) -> list[str]:
    """Return the program and arguments that start pytisserie by one route.

    Parameters
    ----------
    route
        "console script" or "python -m".

    Returns
    -------
    list[str]
        The command, before any pytisserie arguments.
    """

    if route == "python -m":
        return [sys.executable, "-m", "pytisserie"]
    script = shutil.which("pytisserie", path=sysconfig.get_path("scripts"))
    assert script is not None, "the environment has no pytisserie console script"
    return [script]


def _run(route: str, *arguments: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run pytisserie by one route and capture its output.

    Parameters
    ----------
    route
        "console script" or "python -m".
    *arguments
        The arguments passed to pytisserie.
    cwd
        The working folder, outside the repository.

    Returns
    -------
    subprocess.CompletedProcess[str]
        The exit code and output.
    """

    return subprocess.run(  # noqa: S603 - runs this environment's own programs
        [*_command(route), *arguments],
        capture_output=True,
        check=False,
        cwd=cwd,
        text=True,
        timeout=120,
    )


@pytest.mark.parametrize("route", _ROUTES)
def test_version_prints_the_installed_version(route: str, tmp_path: Path) -> None:
    """--version prints the installed version and nothing else.

    Given pytisserie installed in the test environment,
    when it runs with --version as its console script or as python -m,
    then stdout is exactly "pytisserie <installed version>" and a newline, stderr is
    empty, and it exits with 0.
    """

    done = _run(route, "--version", cwd=tmp_path)

    assert (done.returncode, done.stdout, done.stderr) == (
        0,
        f"pytisserie {version('pytisserie')}\n",
        "",
    )


def test_no_arguments_prints_the_help(tmp_path: Path) -> None:
    """With no arguments the command prints its help.

    Given the pytisserie console script,
    when it runs with no arguments,
    then it prints its help to stdout, nothing to stderr, and exits with 0.
    """

    done = _run("console script", cwd=tmp_path)

    assert done.returncode == 0
    assert done.stdout.startswith("usage: pytisserie [-h] [--version]\n")
    assert "--version" in done.stdout.split("\n", 1)[1]
    assert done.stderr == ""


def test_help_under_python_m_names_the_program_pytisserie(tmp_path: Path) -> None:
    """Help under python -m names the program pytisserie, not __main__.py.

    Given pytisserie run as python -m pytisserie,
    when it runs with --help,
    then its usage line names the program pytisserie, nothing goes to stderr, and it
    exits with 0.
    """

    done = _run("python -m", "--help", cwd=tmp_path)

    assert done.returncode == 0
    assert done.stdout.startswith("usage: pytisserie [-h] [--version]\n")
    assert done.stderr == ""


def test_unknown_argument_is_a_usage_error(tmp_path: Path) -> None:
    """An unknown argument prints a usage error to stderr and exits with 2.

    Given the pytisserie console script,
    when it runs with an argument it does not know,
    then it prints the usage and the error to stderr, nothing to stdout, and exits
    with 2.
    """

    done = _run("console script", "--bogus", cwd=tmp_path)

    assert done.returncode == 2
    assert done.stdout == ""
    assert done.stderr.startswith("usage: pytisserie ")
    assert "pytisserie: error: unrecognized arguments: --bogus" in done.stderr
