# Pytisserie

Pytisserie is a data set management layer from IDinsight. It is at an early
stage. For now, its `pytisserie` command reports its version and does nothing
else.

- Docs: <https://idinsight.github.io/Pytisserie/>
- Source code: <https://github.com/IDinsight/Pytisserie>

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

`pytisserie --help` lists the options.

## License

Pytisserie is released under the
[MIT License](https://github.com/IDinsight/Pytisserie/blob/main/LICENSE).

## Contributing

- [CONTRIBUTING.md](https://github.com/IDinsight/Pytisserie/blob/main/CONTRIBUTING.md)
  explains how to propose a change, and links to the development and release
  guides.
- [SECURITY.md](https://github.com/IDinsight/Pytisserie/blob/main/SECURITY.md)
  explains how to report a vulnerability privately.
- Everyone who takes part follows the
  [code of conduct](https://github.com/IDinsight/Pytisserie/blob/main/CODE_OF_CONDUCT.md).
