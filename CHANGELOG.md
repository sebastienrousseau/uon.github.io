# Changelog

All notable changes to uon.me are documented here. The format is based
on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.0.2]

### Added

- The uon.me site, built with ssg 0.0.77 on the uon theme: the original
  single page (hero, feature cards, deep dives, FAQ, download) and a 404
  page served with a 404 status, at the same URL as before.
- Hosting on Cloudflare Workers static assets: `uon-preview` on
  workers.dev for feature branches and `uon` on `uon.me/*` from `main`,
  held back until `UON_APEX_CUTOVER` is `true`, so the apex keeps
  serving the library repository's GitHub Pages site until the owner
  cuts over.
- `/favicon.png`, the old favicon address, redirects (301) to the logo
  on cloudcdn.pro.
- Build checks: colour-token contrast, ssg's quality gate and audit,
  fragment and SRI checks, and canonical URL checks; CodeQL and
  Dependabot for the workflows' actions.

### Changed

- Every claim now comes from the uon README and
  `docs/SECURITY_AND_PQC.md`. The old page called uon post-quantum
  native and a zero-dependency binary, and named eBPF, EndpointSecurity,
  CAEP, AF_VSOCK, ML-DSA and SNTRUP; the docs support none of these, and
  state that the SSH key exchange is still classical.
- The deep-dive cards link to the documents they describe; before, they
  linked nowhere.
- "Get started" links to the setup guide. Before, it tried to load a
  WebAssembly terminal that the site never published, and showed "Boot
  Failed".

## [0.0.1]

### Added

- The repository: README, licences and VERSION.
