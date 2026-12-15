---
title: pytisserie
description:
  Pytisserie is a data set management layer from IDinsight. It is at an early
  stage, and its command only reports its version.
---

Pytisserie is a data set management layer from IDinsight. It is at an early
stage. For now, its `pytisserie` command reports its version and does nothing
else.

## Run it

Pytisserie needs Python 3.13 or later. It supports Python 3.13 and 3.14, on
Windows, macOS and Linux.

Run it with [uv](https://docs.astral.sh/uv/getting-started/installation/),
without installing it first:

```sh
uvx pytisserie --version
```

This prints `pytisserie` and the version, such as `pytisserie 0.1.0`. uvx uses a
Python 3.13 or later that it finds on your computer. If you don't have one, run
`uv python install 3.13` first.

You can also install it with pip, in an environment that runs Python 3.13 or
later:

```sh
pip install pytisserie
pytisserie --version
```

`python -m pytisserie --version` gives the same result, and `pytisserie --help`
lists the options.

## Find your next step

- [Local development](contributing/development/): set up the project, and run
  its tests and checks.
- [The docs site](contributing/docs-site/): preview, build and check this site,
  and write a page.
- [Releases](contributing/releases/): how merged pull requests become releases,
  and the maintainer checklist.
- [Source code and issues](https://github.com/IDinsight/Pytisserie) on GitHub.
