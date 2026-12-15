# Contributing to Pytisserie

## Issues

Use the [issue forms](https://github.com/IDinsight/Pytisserie/issues/new/choose)
to report a bug, suggest a feature, point out a documentation problem or ask a
question. Report a vulnerability privately instead, as
[SECURITY.md](SECURITY.md) explains.

Everyone who takes part follows the [code of conduct](CODE_OF_CONDUCT.md).

## Pull requests

1. Set up the project and run its checks as the
   [development guide](https://idinsight.github.io/Pytisserie/contributing/development/)
   explains.
2. Open a pull request to `main` and fill in the template.
3. Before it can merge, the branch must be up to date with `main` and four
   checks must pass: `Lint and test`, `TruffleHog secret scan`,
   `Conventional Commit PR title` and `Build the docs`.
4. It also needs one approving review from someone with write access to the
   repository. GitHub doesn't let you approve your own pull request.

Repository admins can merge a pull request without the approving review, but not
without the four checks. Nobody can push to `main` directly.

## Pull request titles

Pull requests are merged by squash only. The pull request title becomes the one
commit message on `main`, with the pull request number added by GitHub. The
description doesn't go into the commit.
[release-please](https://github.com/googleapis/release-please) reads these
commit messages to choose the next version, so every title must follow
[Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<optional scope>)!: <description>
```

- The type is one of `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`,
  `refactor`, `revert`, `style` or `test`.
- `!` before the colon marks a breaking change. Leave it out otherwise.
- Examples: `fix: correct the help text`, `docs(readme): fix a broken link` and
  `feat!: require Python 3.14`.

The `Conventional Commit PR title` check fails until the title matches, and runs
again when you edit the title. GitHub names a revert pull request
`Revert "..."`, which fails the check, so rename it to `revert: ...`.

The
[release guide](https://idinsight.github.io/Pytisserie/contributing/releases/)
shows which types make a release and how a release reaches PyPI.

## Guides

The guides are pages on the docs site. Their sources are in
[`docs/src/content/docs/contributing/`](docs/src/content/docs/contributing/).

- [Local development](https://idinsight.github.io/Pytisserie/contributing/development/):
  set up the project, run the tests and checks, and manage dependencies.
- [Releases](https://idinsight.github.io/Pytisserie/contributing/releases/): how
  merged pull requests become releases, and the maintainer checklist.
- [The docs site](https://idinsight.github.io/Pytisserie/contributing/docs-site/):
  preview, build and check the site, and write a page.
