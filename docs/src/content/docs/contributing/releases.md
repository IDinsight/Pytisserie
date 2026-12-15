---
title: Releases
description:
  How a change on main becomes a release on PyPI and the docs site, and the
  steps maintainers do by hand.
---

Pytisserie's releases are driven by commit messages. Nobody edits the version or
the changelog by hand.

## How a release happens

1. Changes reach `main` as squash-merged pull requests, so each pull request
   title becomes a commit message. Titles follow
   [Conventional Commits](https://www.conventionalcommits.org/), as
   [Local development](../development/#pull-request-titles-and-merging)
   explains.
2. After each push to `main`, the `Release Please` workflow runs
   [release-please](https://github.com/googleapis/release-please). It opens or
   updates a release pull request with the next version and its `CHANGELOG.md`
   entry. CI runs on the release pull request as on any other.
3. Merging the release pull request sets the new version in `pyproject.toml`,
   `uv.lock` and `.release-please-manifest.json`, adds the entry to
   `CHANGELOG.md`, tags the commit `vX.Y.Z` and creates a GitHub release.
4. The GitHub release starts the `Release` workflow
   (`.github/workflows/release.yml`). It stops unless the tag is `v` plus the
   package version, which is the check `just check-tag <tag>` runs. Then it
   builds the wheel and sdist with `just build` and uploads them to PyPI with
   [Trusted Publishing](https://docs.pypi.org/trusted-publishers/), so no PyPI
   token is stored anywhere. The upload runs in the `pypi` environment.
5. The new tag starts the `Docs` workflow, which publishes the docs site with
   the new version. See [The docs site](../docs-site/#versions-and-publishing).

The commit type decides the version:

| Commit message                                                                                                       | Release                                                               |
| -------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| `fix: ...`, `perf: ...`, `revert: ...` or `docs: ...`                                                                | Patch, such as 0.1.0 → 0.1.1                                          |
| `feat: ...`                                                                                                          | Minor, such as 0.1.1 → 0.2.0                                          |
| A breaking change of any type, such as `feat!: ...`                                                                  | Minor below 1.0.0, such as 0.2.0 → 0.3.0, and major from 1.0.0 onward |
| `build`, `chore`, `ci`, `refactor`, `style` or `test`, including Dependabot's `build(deps): ...` and `ci(deps): ...` | None                                                                  |

The release pull request covers every commit since the last release, and the
largest change decides the version. A pull request titled `docs: ...` therefore
opens a release pull request for a patch version too. Nothing is published until
the release pull request is merged, so check its version before merging it.

## Make a release

1. Wait for CI to pass on the release pull request, and read its version and
   `CHANGELOG.md` entry.
2. Merge it. release-please opens the release pull request with the maintainer's
   token, so the maintainer is its author and can't approve it. As a repository
   admin, the maintainer merges it without an approving review, by choosing to
   bypass the rules when merging. Anyone else with write access can approve it
   instead.
3. Watch the `Release` workflow in the repository's Actions tab. When the `pypi`
   environment requires a reviewer, the `Publish to PyPI` job waits until a
   reviewer approves it under **Review deployments**.
4. Check that the new version is on [PyPI](https://pypi.org/project/pytisserie/)
   and that `uvx pytisserie@<version> --version` prints it.
5. Check that the docs site shows the new version.

If the `Release` workflow fails before publishing, fix the cause and re-run the
workflow from the Actions tab. PyPI never accepts the same version twice, so a
version that was published can't be replaced, only followed by a new release.

## Where the version comes from

The package version is the `version` in the `[project]` table of
`pyproject.toml`. It is `0.0.0` until the first release. `pytisserie --version`
reads the version from the installed package's metadata, so no Python file holds
a copy. release-please updates `pyproject.toml`, `uv.lock` and
`.release-please-manifest.json` together.

`.release-please-manifest.json` holds the latest released version, and
release-please works out the next one from it and the commits since that
version's tag. Before the first release the manifest is empty, and
`initial-version` in `release-please-config.json` makes the first release 0.1.0.

## Maintainer checklist

These steps are done by hand, outside the repository.

### The release-please token

release-please uses a fine-grained personal access token. Pull requests and
releases made with a workflow's own token start no workflows, so CI wouldn't run
on the release pull request and the `Release` workflow wouldn't start.

1. On GitHub, open **Settings → Developer settings → Personal access tokens →
   Fine-grained tokens** and select **Generate new token**.
2. Set the resource owner to `IDinsight`, and give the token access to the
   `Pytisserie` repository only.
3. Under repository permissions, give it read and write access to **Contents**,
   **Issues** and **Pull requests**.
4. Choose an expiry that IDinsight's policy allows. If IDinsight requires
   approval for fine-grained tokens, the token works once an organization owner
   approves it.
5. In the repository, open **Settings → Environments → release-please** and add
   the token as an environment secret named `RELEASE_PLEASE_TOKEN`.

Only `main` can deploy to the `release-please` environment, so only workflow
runs on `main` can use the token.

A `Release Please` run on a push to `main` fails while the secret is missing or
has expired. After storing a new token, start the `Release Please` workflow on
`main` from the Actions tab with **Run workflow**. Before the token expires,
create a new one the same way and replace the secret.

### PyPI Trusted Publishing

The `pytisserie` project on PyPI belongs to IDinsight's PyPI organization.
Before the first release, register a pending trusted publisher on the
organization. The first upload then creates the project inside the organization.

1. Sign in to [PyPI](https://pypi.org/) with an account that belongs to the
   `idinsight` organization.
2. Open **Your organizations**, select `idinsight` and open the **Publishing**
   tab in its sidebar.
3. Add a pending GitHub publisher with these values:

   | Field             | Value         |
   | ----------------- | ------------- |
   | PyPI project name | `pytisserie`  |
   | Owner             | `IDinsight`   |
   | Repository name   | `Pytisserie`  |
   | Workflow name     | `release.yml` |
   | Environment name  | `pypi`        |

Create the publisher from the organization, never from a personal account. A
personal pending publisher would make the project yours instead of IDinsight's.
If your role in the organization can't add a publisher, ask an organization
Owner to add it or to give you a role that can.

A pending publisher doesn't reserve the name. If someone else registers
`pytisserie` on PyPI first, the publisher stops working, so register it shortly
before the first release.

### GitHub settings

The repository uses the settings below. To apply them again, for example on a
new repository, use these values.

**Pull requests** (**Settings → General → Pull Requests**):

- **Allow merge commits**: off.
- **Allow squash merging**: on, with the default commit message set to **Pull
  request title**.
- **Allow rebase merging**: off.
- **Always suggest updating pull request branches**: on.
- **Automatically delete head branches**: on.

**Environments** (**Settings → Environments**). Each one limits deployments to
**Selected branches and tags**:

| Environment      | Allowed branches and tags | Other settings                                  |
| ---------------- | ------------------------- | ----------------------------------------------- |
| `release-please` | Branch `main`             | Secret `RELEASE_PLEASE_TOKEN`                   |
| `pypi`           | Tags matching `v*`        | Required reviewer once the repository is public |
| `github-pages`   | Branch `main`, tags `v*`  | GitHub creates it when Pages is set up          |

**GitHub Pages** (**Settings → Pages**): the source is **GitHub Actions**. The
site at `https://idinsight.github.io/Pytisserie/` is public as soon as anything
is published to it, even while the repository is private.

**Actions** (**Settings → Actions → General**), under workflow permissions:

- The default permissions are read and write. Every workflow sets the
  permissions it needs.
- **Allow GitHub Actions to create and approve pull requests**: off, so that no
  workflow can approve a pull request. This also stops workflows from opening
  pull requests with their own token. release-please uses its own token, so it
  isn't affected.

**Rulesets** (**Settings → Rules → Rulesets**): two branch rulesets, `main` and
`main-review`. GitHub applies the rules of both to the default branch, and where
both set the same rule, the stricter setting applies. A ruleset's bypass list
covers only that ruleset's rules. The approval rule has its own ruleset so that
repository admins can skip the approval while the checks in `main` still apply
to everyone.

The `main` ruleset. Create it after the four checks below have run on a pull
request in the repository.

- Enforcement: **Active**, with an empty bypass list, so nobody can skip its
  rules.
- Target: the default branch.
- **Restrict deletions** and **Block force pushes**.
- **Require a pull request before merging**, with 0 required approvals and
  squash as the only allowed merge method. Every other pull request option is
  off, including the one GitHub's API calls
  `require_extra_approval_for_unattributed_changes`.
- **Require status checks to pass**, with **Require branches to be up to date
  before merging** on, and these four checks, each from GitHub Actions:
  `Lint and test`, `TruffleHog secret scan`, `Conventional Commit PR title` and
  `Build the docs`.

The `main-review` ruleset. Turn off **Allow GitHub Actions to create and approve
pull requests** first, so that no workflow can approve a pull request while this
ruleset exists.

- Enforcement: **Active**.
- Target: the default branch.
- Bypass list: the repository admin role, set to **For pull requests only**.
  Repository admins can then merge a pull request without its approving review,
  but can't push to `main` directly.
- **Require a pull request before merging**, with 1 required approval and squash
  as the only allowed merge method. Every other pull request option is off, as
  in `main`. Only approvals from people with write access count.
- No other rules.

### Making the repository public

GitHub offers some settings to this repository only once it is public. When it
is made public, apply them in this order:

1. In **Settings**, turn on **Private vulnerability reporting**, so that the
   process in `SECURITY.md` works.
2. Turn on **Secret scanning** and its **Push protection**.
3. In **Settings → Environments → pypi**, add `@MustafaAkolawala` as a required
   reviewer, and leave **Prevent self-review** off. Releases are created with
   the maintainer's own token, so preventing self-review would stop the only
   reviewer from approving the upload.

### The first release

The first release pull request opens after the first pull request that makes a
release, such as a `feat: ...` one, is merged into `main`. Do these steps in
order:

1. Store the release-please token, as described above, before that pull request
   is merged.
2. Make the repository public and apply the settings above, including the `pypi`
   required reviewer. Don't merge the release pull request before the reviewer
   rule is active, or the upload to PyPI would run without approval.
3. Register the PyPI pending trusted publisher, as described above.
4. Merge the release pull request for 0.1.0, bypassing the approval as
   [Make a release](#make-a-release) describes. This creates the `v0.1.0` tag
   and its GitHub release.
5. In the `Release` workflow's run, approve the `pypi` deployment.
6. Check that `uvx pytisserie@0.1.0 --version` prints `pytisserie 0.1.0`.
7. Check that [IDinsight's PyPI organization](https://pypi.org/org/idinsight/)
   lists `pytisserie`.
8. Check that the `v0.1.0` tag's `Docs` run published the site at
   `https://idinsight.github.io/Pytisserie/`.
