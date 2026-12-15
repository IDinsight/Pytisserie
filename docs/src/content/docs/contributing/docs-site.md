---
title: The docs site
description:
  Preview, build and check the docs site, write a page, and learn how the
  versioned site is published.
---

The docs site is built with [Astro](https://astro.build/) and
[Starlight](https://starlight.astro.build/) and lives in `docs/`. Its pages are
Markdown files in `docs/src/content/docs/`. The sidebar is set in
`docs/astro.config.mjs`.

## Prerequisites

Besides the tools in [Local development](../development/), the site needs:

- [Node.js](https://nodejs.org/) 22.23.4 or later, the version
  `docs/package.json` requires. CI and the git hooks use 24.22.3.
- [pnpm](https://pnpm.io/installation) 10.34.5, the version `docs/package.json`
  names. `corepack enable` sets it up from that file, or install it with
  `npm install -g pnpm@10.34.5`.

The site's own packages are pinned in `docs/pnpm-lock.yaml`. The recipes below
install them from the lock file.

## Preview the site

```sh
just docs
```

This serves the site with live reload. Open the address it prints, which ends in
`/Pytisserie/`. Changes to pages show up as you save them.

## Build and check it

```sh
just docs-build
```

This builds the site from the current tree into `docs/dist/` and then checks
every internal link and `#fragment` in it. A broken link fails the build. CI
runs the same build and check on every pull request to `main`, as the
`Build the docs` check, and a pull request can't merge while it fails.

## Write a page

- Write pages in Markdown (`.md`), with a `title` and `description` in the front
  matter. `just lint-markdown` formats them with Prettier and checks them with
  markdownlint, and the git hook does the same on commit.
- Link to other pages with relative links, such as `../releases/`. The site is
  served at `/Pytisserie/` and each release at `/Pytisserie/v/<version>/`, and
  relative links work in both.
- Add each new page to the sidebar in `docs/astro.config.mjs`.

## Versions and publishing

The published site has one version per release, from v0.1.0 on. The latest
release is at `https://idinsight.github.io/Pytisserie/`, and every release is
also at `/Pytisserie/v/<version>/`, with a version selector on each page.

To build all versions locally, fetch the tags and run the versioned build:

```sh
git fetch --tags
cd docs
pnpm install --frozen-lockfile
pnpm run build:versions
pnpm run check-links
```

Each version's pages come from its release tag (`v<version>`). The version
selector, styles and components come from the current checkout, so they are the
same on every version. The build fails when there is no release tag of v0.1.0 or
later.

The `Docs` workflow (`.github/workflows/docs.yml`) publishes the site to GitHub
Pages:

- Pull requests to `main` build the current tree and check its links. Nothing is
  published.
- Pushes to `main`, release tags and manual runs build every released version,
  or the current tree while there is no release tag. Only a push publishes, and
  only when the package version on `main` has its release tag. A manual run
  builds and checks the site but never publishes it.

In practice, the site is published when a release tag is pushed. Because pages
come from release tags, a docs change merged into `main` reaches the published
site with the next release.

To publish the site again, for example after a failed deployment, open the
`Docs` run of the latest push to `main` or of the latest release tag in the
repository's Actions tab and re-run it.
