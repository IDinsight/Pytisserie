#!/usr/bin/env python3
"""Install the built wheel in a fresh environment and run the pytisserie command.

The script makes a new virtual environment with venv and installs the wheel with pip.
It checks that pytisserie --version and python -m pytisserie --version print the
wheel's version there, and that the package loads from that environment rather than
from this repository. It then runs the wheel with uvx in an isolated environment that
reuses nothing uv has cached, as a user runs the package from PyPI.

It uses the standard library only, so any Python 3.13 or later can run it, on Windows,
macOS or Linux. Run it from anywhere, after just build:

    python scripts/smoke_installed_wheel.py [--wheel <wheel file>]

It prints one line per check and exits with 1 if any check fails.
"""

# Standard Library
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

# Python code the installed pytisserie runs to print where it was imported from.
_LOCATION_CHECK = "import pytisserie; print(pytisserie.__file__)"

# The repository root, whose dist/ folder holds the built wheel.
REPO_ROOT = Path(__file__).resolve().parents[1]

# The most seconds one step may take: the environment, the installation or a check.
RUN_TIMEOUT_SECONDS = 300


@dataclass
class _Checks:
    """The checks made so far, printed as they are added."""

    failed: list[str] = field(default_factory=list)
    """The names of the checks that failed."""

    passed: int = 0
    """How many checks passed."""

    def add(self, *, detail: str = "", name: str, ok: bool) -> None:
        """Record and print one check.

        Parameters
        ----------
        detail
            What went wrong, printed under a failed check.
        name
            What was checked.
        ok
            Whether the check passed.
        """

        if ok:
            self.passed += 1
            print(f"PASS {name}", flush=True)
            return
        self.failed.append(name)
        print(f"FAIL {name}", flush=True)
        if detail:
            print("  " + detail.strip().replace("\n", "\n  "), flush=True)


@dataclass(frozen=True)
class _Venv:
    """A virtual environment."""

    path: Path
    """Its folder."""

    def program(self, name: str) -> str:
        """Find a program in the environment, such as python or pytisserie.

        Parameters
        ----------
        name
            The program's name, without .exe.

        Returns
        -------
        str
            The program's full path.

        Raises
        ------
        SystemExit
            If the environment has no such program.
        """

        # Windows puts programs in Scripts\ as .exe files; `which` adds the extension.
        folder = self.path / ("Scripts" if os.name == "nt" else "bin")
        found = shutil.which(name, path=str(folder))
        if found is None:
            raise SystemExit(f"{name} is not in {folder}")
        return found


@dataclass(frozen=True)
class _Smoke:
    """What the checks share."""

    checks: _Checks
    """Where the results go."""

    env: dict[str, str]
    """The child processes' environment."""

    folder: Path
    """The temporary folder, outside the repository, where every check runs."""

    version: str
    """The wheel's version, which every check expects."""


def _check_location(*, smoke: _Smoke, venv: _Venv) -> None:
    """Check that the environment's Python imports pytisserie from the environment.

    Parameters
    ----------
    smoke
        The environment, folder and results the checks share.
    venv
        The environment pytisserie is installed in.
    """

    result = _run(
        [venv.program("python"), "-c", _LOCATION_CHECK], cwd=smoke.folder, env=smoke.env
    )
    lines = result.stdout.splitlines()
    # On macOS the temporary folder is a symbolic link (/var to /private/var), so both
    # paths are resolved before comparing.
    imported = Path(lines[0]).resolve() if lines else None
    smoke.checks.add(
        detail=f"pytisserie was imported from {imported}\n{result.stderr}",
        name="pytisserie loads from the new environment",
        ok=result.returncode == 0
        and imported is not None
        and imported.is_relative_to(venv.path.resolve()),
    )


def _check_version(*, command: Sequence[str], name: str, smoke: _Smoke) -> None:
    """Check that a command prints the wheel's version and exits with 0.

    Parameters
    ----------
    command
        The command that prints the version.
    name
        The command as the check's name shows it.
    smoke
        The environment, folder, version and results the checks share.
    """

    expected = f"pytisserie {smoke.version}"
    result = _run(command, cwd=smoke.folder, env=smoke.env)
    smoke.checks.add(
        detail=result.stdout + result.stderr,
        name=f"{name} prints {expected}",
        ok=result.returncode == 0 and result.stdout.strip() == expected,
    )


def _find_wheel(wheel: Path | None) -> Path:
    """Return the wheel to install: the one given, or the only one in dist/.

    Parameters
    ----------
    wheel
        The wheel given on the command line, if any.

    Returns
    -------
    Path
        The wheel's absolute path.

    Raises
    ------
    SystemExit
        If the given wheel does not exist, or dist/ does not hold exactly one.
    """

    if wheel is not None:
        if not wheel.is_file():
            raise SystemExit(f"No such wheel: {wheel}")
        return wheel.resolve()

    found = sorted((REPO_ROOT / "dist").glob("pytisserie-*.whl"))
    if len(found) != 1:
        names = ", ".join(path.name for path in found) or "none"
        raise SystemExit(
            f"Expected one pytisserie wheel in dist/, found {names}. Run `just build` "
            "or pass --wheel."
        )
    return found[0]


def _install(*, env: dict[str, str], folder: Path, wheel: Path) -> _Venv:
    """Create a virtual environment and install the wheel in it with pip.

    Parameters
    ----------
    env
        The child processes' environment.
    folder
        Where to create the environment.
    wheel
        The wheel to install.

    Returns
    -------
    _Venv
        The environment, with pytisserie installed.

    Raises
    ------
    SystemExit
        If the environment cannot be created or the installation fails.
    """

    print(f"Creating a virtual environment in {folder}", flush=True)
    created = _run(
        [sys.executable, "-m", "venv", str(folder)], cwd=folder.parent, env=env
    )
    if created.returncode != 0:
        raise SystemExit(f"venv failed:\n{created.stdout}{created.stderr}")
    venv = _Venv(path=folder)

    print(f"Installing {wheel.name} with pip", flush=True)
    installed = _run(
        [venv.program("python"), "-m", "pip", "install", "--no-input", str(wheel)],
        cwd=folder.parent,
        env=env,
    )
    if installed.returncode != 0:
        raise SystemExit(f"pip install failed:\n{installed.stdout}{installed.stderr}")
    return venv


def _run(
    command: Sequence[str], *, cwd: Path, env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    """Run a program without a shell and capture its output.

    Parameters
    ----------
    command
        The program and its arguments.
    cwd
        The working folder.
    env
        The environment.

    Returns
    -------
    subprocess.CompletedProcess[str]
        The exit code and output. Output that is not UTF-8, such as a Windows code
        page, is decoded with replacement characters rather than failing.
    """

    return subprocess.run(  # noqa: S603 - the programs come from this script
        command,
        capture_output=True,
        check=False,
        cwd=cwd,
        encoding="utf-8",
        env=env,
        errors="replace",
        stdin=subprocess.DEVNULL,
        timeout=RUN_TIMEOUT_SECONDS,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Install the wheel, run the smoke checks and print their results.

    Parameters
    ----------
    argv
        The command-line arguments, or None to read them from sys.argv.

    Returns
    -------
    int
        0 when every check passes, 1 otherwise.
    """

    parser = argparse.ArgumentParser(
        description="Install a pytisserie wheel in a fresh environment with pip and "
        "run it with uvx, checking that the pytisserie command prints its version."
    )
    parser.add_argument(
        "--wheel",
        help="the wheel to install (default: the only pytisserie wheel in dist/)",
        type=Path,
    )
    arguments = parser.parse_args(argv)
    wheel = _find_wheel(arguments.wheel)
    checks = _Checks()

    with tempfile.TemporaryDirectory(
        ignore_cleanup_errors=True, prefix="pytisserie-smoke-"
    ) as temporary:
        # Every check runs in this folder, outside the repository, so no project
        # setting of this repository applies to it.
        smoke = _Smoke(
            checks=checks,
            env={**os.environ, "PIP_DISABLE_PIP_VERSION_CHECK": "1"},
            folder=Path(temporary),
            version=wheel.name.split("-")[1],
        )
        venv = _install(env=smoke.env, folder=smoke.folder / "venv", wheel=wheel)
        _check_version(
            command=[venv.program("pytisserie"), "--version"],
            name="pytisserie --version",
            smoke=smoke,
        )
        _check_version(
            command=[venv.program("python"), "-m", "pytisserie", "--version"],
            name="python -m pytisserie --version",
            smoke=smoke,
        )
        _check_location(smoke=smoke, venv=venv)

        uvx_name = f"uvx --isolated --refresh --from {wheel.name} pytisserie --version"
        uvx = shutil.which("uvx")
        if uvx is None:
            checks.add(detail="uvx is not on PATH; install uv", name=uvx_name, ok=False)
        else:
            _check_version(
                command=[
                    uvx,
                    "--isolated",
                    "--refresh",
                    "--from",
                    str(wheel),
                    "pytisserie",
                    "--version",
                ],
                name=uvx_name,
                smoke=smoke,
            )

    total = checks.passed + len(checks.failed)
    print(f"{checks.passed} of {total} checks passed", flush=True)
    return 1 if checks.failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
