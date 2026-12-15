# pytisserie task runner. Run `just` to list the recipes.
#
# Every tool comes from the locked dev environment (`uv.lock`) through `uv run`, so
# recipes, git hooks and CI use the same versions.

set shell := ["bash", "-euo", "pipefail", "-c"]

# List the available recipes
default:
    @just --list

# Build the wheel and sdist into a fresh dist/, then check their metadata as PyPI would
build:
    rm -rf dist
    uv build
    uv run --locked twine check --strict dist/*
    uv run --locked python -c 'import sys, tomllib; n = len(tomllib.load(open("pyproject.toml", "rb"))["project"]["description"]); sys.exit(f"description in pyproject.toml has {n} characters, and PyPI accepts at most 512" if n > 512 else 0)'

# Check that a release tag is v plus the package version (release.yml runs this)
[positional-arguments]
check-tag tag:
    #!/usr/bin/env bash
    set -euo pipefail
    # The tag arrives as "$1" and is never pasted into the script text.
    version="$(uv version --short)"
    if [[ "$1" != "v$version" ]]; then
        echo "Release tag $1 does not match the package version $version (expected v$version)." >&2
        exit 1
    fi

# Remove the dev environment, caches and build output (run `just install` afterwards)
clean:
    rm -rf .venv build dist .cache .coverage .coverage.* htmlcov .pytest_cache .ruff_cache .mypy_cache
    rm -rf docs/.astro docs/dist docs/node_modules
    find . -name __pycache__ -type d -prune -exec rm -rf {} +
    find . -name '*.egg-info' -type d -prune -exec rm -rf {} +

# Install the docs site's packages from its lock file and serve the site with live reload
[working-directory('docs')]
docs:
    pnpm install --frozen-lockfile
    pnpm run dev

# Build the docs site from the current tree, then check its internal links and fragments
[working-directory('docs')]
docs-build:
    pnpm install --frozen-lockfile
    pnpm run build
    pnpm run check-links

# Create the dev environment from uv.lock (fails if the lock is out of date) and install the git hooks
install:
    uv sync --locked
    uv run --locked prek install

# Run every lint recipe
lint: lint-markdown lint-python lint-workflows

# Format every Markdown file with Prettier, then lint it with markdownlint
lint-markdown:
    uv run --locked prek exec prettier-markdown -- node scripts/format_markdown.mjs
    uv run --locked prek run markdownlint-cli2 --all-files

# Fix and format the Python code, then type-check it and check docstring coverage
lint-python:
    uv run --locked ruff check --fix scripts src tests
    uv run --locked ruff format scripts src tests
    uv run --locked ty check scripts src tests
    uv run --locked interrogate scripts src tests

# Audit the GitHub Actions workflows, the hook config and the Dependabot config with zizmor
lint-workflows:
    uv run --locked zizmor --persona=auditor .

# Run the tests in parallel, then any docstring examples in src/, in random order and stop at the first failure, then report their coverage; KEEP_GOING=1 runs them all and writes every failure to .cache/test-errors
test:
    #!/usr/bin/env bash
    set -euo pipefail
    # The tests run in one worker process per CPU (pytest-xdist). The docstring
    # examples run in a pytest session of their own: collecting src/ puts it on
    # sys.path, which the tests forbid so that they use the installed package.
    # Pytest exits 5 when a session collects nothing, so the examples session runs
    # only when src/ has examples. Both sessions write their coverage to .coverage,
    # and the last one prints the report over both. A failure prints no report.
    examples=0
    if grep -rqE '^[[:space:]]*>>>' --include='*.py' src; then
        examples=1
    fi
    # The tests session prints the report only when no examples session follows.
    report="term-missing"
    if [[ "$examples" == "1" ]]; then
        report=""
    fi
    if [[ "${KEEP_GOING:-0}" != "1" ]]; then
        uv run --locked pytest --exitfirst --numprocesses auto --cov \
            --cov-report="$report" --no-cov-on-fail
        if [[ "$examples" == "1" ]]; then
            uv run --locked pytest --exitfirst --doctest-modules src --cov --cov-append \
                --cov-report=term-missing --no-cov-on-fail
        fi
        exit 0
    fi

    # Run every test and example, show the output as usual, and keep pytest's failure
    # and error sections plus its short summaries in .cache/test-errors.
    mkdir -p .cache
    log=".cache/test-output"
    trap 'rm -f "$log"' EXIT
    status=0
    uv run --locked pytest --numprocesses auto --tb=long -rfE --cov \
        --cov-report="$report" --no-cov-on-fail 2>&1 | tee "$log" || status=$?
    if [[ "$examples" == "1" ]]; then
        report="term-missing"
        if [[ "$status" != "0" ]]; then
            report=""
        fi
        uv run --locked pytest --tb=long -rfE --doctest-modules src --cov --cov-append \
            --cov-report="$report" --no-cov-on-fail 2>&1 | tee -a "$log" || status=$?
    fi
    awk '/^=+ (FAILURES|ERRORS) =+$/ { keep = 1 } keep' "$log" > .cache/test-errors
    # With no failure, keep each session's summary line (an interpreter warning can
    # print after it, so the log's last line is not always the summary).
    if [[ ! -s .cache/test-errors ]]; then
        grep -E '^=+ .+ in [0-9.]+s' "$log" > .cache/test-errors || tail -n 1 "$log" > .cache/test-errors
    fi
    echo "Test failures and errors written to .cache/test-errors"
    exit "$status"
