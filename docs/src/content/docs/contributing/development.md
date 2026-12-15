---
title: Local development
description:
  Set up pytisserie for development, and run its tests, linters and git hooks
  with just.
---

This page is for people changing Pytisserie itself. To use it, see the
[overview](../../).

## Prerequisites

- [git](https://git-scm.com/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.8.1 or later
- [just](https://just.systems/man/en/packages.html), a recent version, for
  example with `uv tool install rust-just` or `brew install just`. The repo pins
  just 1.59.0 in `pyproject.toml`.

Everything else is pinned in the repo, so you don't need to install it yourself.
[prek](https://prek.j178.dev/) (which runs the git hooks), Ruff, ty,
interrogate, pytest, coverage.py, detect-secrets, twine and zizmor are pinned in
`pyproject.toml` and installed into `.venv` by `just install`. Run one directly
with `uv run`, for example `uv run --locked prek run --all-files`. Prettier and
markdownlint, and the Node.js they run on, are pinned in
`.pre-commit-config.yaml`. prek sets them up the first time a git hook or
`just lint-markdown` needs them.

Without just installed, `uv run --locked just <recipe>` runs the pinned just
instead.

The dev environment uses Python 3.13, the version in `.python-version`. The docs
site also needs Node.js and pnpm. See [The docs site](../docs-site/).

The recipes use bash, so on Windows run them from Git Bash or WSL.

## Get started

```sh
git clone https://github.com/IDinsight/Pytisserie.git
cd Pytisserie
just install
just test
```

## Commands

| Command                | What it does                                                                                                           |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `just`                 | List every recipe                                                                                                      |
| `just build`           | Build the wheel and sdist into a fresh `dist/`, check their metadata as PyPI would, and check the description's length |
| `just check-tag <tag>` | Check that a release tag is `v` plus the package version, as the `Release` workflow does                               |
| `just clean`           | Remove `.venv`, caches, build output and the docs site's packages and build (run `just install` afterwards)            |
| `just docs`            | Serve the docs site with live reload                                                                                   |
| `just docs-build`      | Build the docs site, then check its internal links and fragments                                                       |
| `just install`         | Create `.venv` from `uv.lock` (fails if the lock is out of date) and install the git hooks                             |
| `just lint`            | Run every lint recipe below                                                                                            |
| `just lint-markdown`   | Format every Markdown file with Prettier, then lint it with markdownlint                                               |
| `just lint-python`     | Fix and format the Python code with Ruff, type-check it with ty, and check docstring coverage with interrogate         |
| `just lint-workflows`  | Audit the GitHub Actions workflows, the hook config and the Dependabot config with zizmor                              |
| `just test`            | Run the tests in random order and in parallel, stop at the first failure, then report coverage                         |

## Tests

- `just test` runs the tests in parallel, one worker per CPU, and stops at the
  first failure. To run everything and collect every failure instead, use
  `KEEP_GOING=1 just test`. The failures and errors are also written to
  `.cache/test-errors`. When the code in `src/` has docstring examples,
  `just test` runs them too, after the tests.
- When every test passes, `just test` prints a coverage report. It lists each
  module of the `pytisserie` package with its statements and branches, the lines
  and branches no test ran, and its percentage, then the total. Code a test runs
  in a child process, such as `python -m pytisserie`, counts too. There is no
  minimum, so the figure never fails `just test`. When a test fails, no report
  prints. The coverage data is kept in `.coverage`, which git ignores.
- Tests run in a random order. pytest prints the seed at the top
  (`Using --randomly-seed=...`). `uv run --locked pytest --randomly-seed=<seed>`
  runs the tests again in that order, in one process.
- The tests import the installed package, not `src/`, so they test what users
  get. `.venv` holds a strict editable install, which contains only the files a
  wheel would contain, so a file left out of the package fails the tests.

CI runs on every pull request to `main` and every push to `main`:

- On Python 3.13 and 3.14, it runs every git hook on every file, then
  `just lint`, fails if `just lint` changed a file, and runs `just test`.
- On Linux, macOS and Windows, it runs `just build` and then
  `scripts/smoke_installed_wheel.py`. The script installs the wheel with pip in
  a fresh environment and checks that `pytisserie --version` and
  `python -m pytisserie --version` print the wheel's version there. Then it runs
  the wheel with `uvx`, as a user runs the package from PyPI.
- The `Lint and test` check passes only when every one of these jobs succeeds.

## Dependencies

`uv add` and `uv remove` update `pyproject.toml` and `uv.lock` and sync `.venv`
in one step.

| Task                                    | Command                                                    |
| --------------------------------------- | ---------------------------------------------------------- |
| Add a dev tool (test, lint, type check) | `uv add --dev "<package>==<version>"`                      |
| Add a runtime dependency                | `uv add <package>`                                         |
| Upgrade a dev tool                      | `uv add --dev "<package>==<new version>"`                  |
| Upgrade a runtime dependency            | `uv lock --upgrade-package <package>`, then `just install` |
| Remove a dependency                     | `uv remove <package>` (with `--dev` for a dev tool)        |
| After editing `pyproject.toml` by hand  | `uv lock`, then `just install`                             |
| Rebuild `.venv` from scratch            | `just clean`, then `just install`                          |

- Pytisserie has no runtime dependencies yet.
- Dev tools are pinned to an exact version (`==`), so everyone and CI run the
  same one. Runtime dependencies get a minimum version (`uv add` writes `>=`),
  so Pytisserie installs alongside other packages.
- Afterwards, run `just lint` and `just test`, and commit `pyproject.toml` and
  `uv.lock` together. CI fails if the lock does not match `pyproject.toml`.
- After pulling someone else's dependency change, run `just install`.
- Each month, Dependabot opens up to four pull requests that move the pins to
  newer releases, one for each kind of pin: the GitHub Actions in the workflows,
  the docs site's npm packages, the git hooks' versions and the Python packages
  in `uv.lock`. It proposes only releases that are at least 7 days old.

## Git hooks

`just install` installs a git hook, so prek runs the checks when you commit.
They check file hygiene, Markdown formatting and linting, secrets against the
committed `.secrets.baseline`, Python formatting, linting, type checks and
docstring coverage, and the security of the GitHub Actions workflows.

Most hooks check only the files in the commit. A few check the whole tree
whenever the commit touches a file they cover: Prettier and markdownlint check
every Markdown file, ty and interrogate check all of `scripts/`, `src/` and
`tests/`, and zizmor checks the workflows and the hook and Dependabot configs.
To run every hook on every file, use `uv run --locked prek run --all-files`.

## Pull request titles and merging

Pull requests to `main` are merged by squash only. The pull request title
becomes the one commit message on `main`, with the pull request number added by
GitHub, and the description doesn't go into the commit.
[release-please](https://github.com/googleapis/release-please) works out each
release from these messages, so the title must follow
[Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<optional scope>)!: <description>
```

- The type is one of `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`,
  `refactor`, `revert`, `style` or `test`.
- `!` before the colon marks a breaking change. Because the description isn't
  part of the commit, the title is the only place to mark one.
- Examples: `fix: correct the help text`, `docs(readme): fix a broken link` and
  `feat!: require Python 3.14`.

The `Conventional Commit PR title` check fails until the title matches, and runs
again when you edit the title. GitHub names a revert pull request
`Revert "..."`, which fails the check, so rename it to `revert: ...`.

A pull request can merge only when its branch is up to date with `main` and four
checks pass: `Lint and test`, `TruffleHog secret scan` (which scans the pull
request's commits for verified secrets), `Conventional Commit PR title` and
`Build the docs`. [Releases](../releases/) shows which titles make a release.

It also needs one approving review from someone with write access to the
repository. GitHub doesn't let authors approve their own pull requests, and
Dependabot's pull requests need a review like any other. Repository admins can
merge a pull request without the review, by choosing to bypass the rules when
they merge it. They can't skip the four checks, and nobody can push to `main`
directly.
