<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# uon.me

The website for [uon](https://github.com/sebastienrousseau/uon), the CLI
that runs remote commands only after a fresh FIDO2 approval: each command
is signed by a hardware authenticator, verified on the target through
OpenSSH `ForceCommand`, and run by a least-privilege broker.

## Build

```sh
mise install        # ssg 0.0.77, pinned in mise.toml
make build          # builds public/ and runs every check
make serve          # builds, then serves public/ on http://127.0.0.1:8000
```

`make build` runs the colour-token contrast gate, `ssg build`, the
post-build and pruning steps, `ssg audit` and the canonical URL checks.

## Theme

`_layouts/` is the anonymous Keyless theme (`themes/keyless`) from
[ssg-themes.github.io](https://github.com/sebastienrousseau/ssg-themes.github.io).
The layouts print no brand: the site name, logo, links, copy and
copyright holder are front matter in `_posts/`, the same brand keys on
every page. Change the theme there first, then run
`make theme-sync THEME_DIR=<ssg-themes>/themes/keyless` and bump
`THEME_SHA` in `.github/workflows/quality-gate.yml`.

## Deploy

`public/` is served by Cloudflare Workers static assets (`wrangler.jsonc`):
`uon-site-preview` on workers.dev from `feat/**` branches, and `uon-site` on
`uon.me/*` from `main` once the `UON_APEX_CUTOVER` repository variable is
`true`. See [docs/WEBSITE-RUNBOOK.md](docs/WEBSITE-RUNBOOK.md).

## License

This website is dual-licensed under either of
[Apache License, Version 2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT), at
your option. The uon software itself is licensed under the
[GNU AGPLv3](https://github.com/sebastienrousseau/uon/blob/main/LICENSE).
