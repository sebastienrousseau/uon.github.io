<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# uon.me Website Runbook

Domain: uon.me · Repository: sebastienrousseau/uon.github.io · Worker: uon
Last verified: 2026-12-08

Part 2 of `WEBSITE-STANDARD.md` with the placeholders filled:
{{SITE}} uon.me, {{OUTPUT_DIR}} `public`, {{CONTACT}}
<https://github.com/sebastienrousseau/uon/security/advisories/new>,
{{POLICY_URL}} <https://github.com/sebastienrousseau/uon/security/policy>,
{{RETIRED}} `/favicon.png` (to the logo on cloudcdn.pro). uon.me was a
single hand-written page, built by `src/uon_site/build.js` in
sebastienrousseau/uon and published by that repository's GitHub Pages
site; it served no API documentation, so nothing moves to docs.uon.me.

## 1. Hosting and deploy

- [x] Workers named by product and type
  (2026-12-29: `uon` is now `uon-site` and `uon-preview` is now
  `uon-site-preview`; earlier entries use the old names.)
- [x] wrangler config: preview and env.production, route uon.me/*
  (2026-12-08: `wrangler.jsonc`, `uon-preview` with workers_dev,
  `env.production` `uon` with route `uon.me/*`, zone `uon.me`.)
- [x] not_found_handling 404-page; html_handling auto-trailing-slash
  (2026-12-08: `wrangler dev` (wrangler 4.168.0) on the built `public/`:
  `/` 200, `/no-such-page` 404, `/404` and `/404/` 404 through
  `worker/notFound.js`, `/index.html` 307 to `/`.)
- [x] Deploy workflow: preview on pull requests, production from main
  (2026-12-08: `deploy-cloudflare.yml`: dry run on pull requests, preview
  on `feat/**` pushes, production from `main` gated on the
  `UON_APEX_CUTOVER` variable.)
- [ ] Deploy token created by the owner and stored as a secret.
  Pending: the repository does not exist yet; `/tmp/uon.github.io/finish-release.sh`
  creates it and sets both secrets.
- [x] GitHub Pages kept as fallback until one release has shipped.
  Not applicable: this repository never published to GitHub Pages; the
  previous apex origin is the library repository's Pages site, retired
  only after this site serves the apex from its Worker.

## 2. Cloudflare zone

- [ ] DNSSEC on, DS at registrar, AD returned. Pending: owner zone script
  (2026-12-08: `dig +dnssec uon.me @1.1.1.1` returns no `ad` flag).
- [x] Apex and www proxied; verification records DNS-only (2026-12-08:
  apex and www resolve to Cloudflare addresses 104.21.70.238 and
  172.67.140.123; the Google verification is a TXT record.)
- [x] SPF -all, DMARC reject, null MX (2026-12-08: TXT `v=spf1 -all`,
  `_dmarc` `p=reject; sp=reject`, MX `0 .`.) The empty DKIM wildcard
  was not checked.
- [x] CAA (2026-12-08: issue and issuewild for letsencrypt.org, pki.goog,
  digicert.com, comodoca.com and ssl.com, the authorities Cloudflare
  uses.)
- [ ] Full (strict), TLS >= 1.2, TLS 1.3, Always HTTPS, HTTPS rewrites.
  Pending: owner zone script (2026-12-08: `http://uon.me/` answers 301
  to `https://uon.me/`).
- [x] HSTS 12 months, includeSubDomains, preload (2026-12-08: the apex
  sends `strict-transport-security: max-age=31536000; includeSubDomains;
  preload`.) Preload list submission not checked.
- [x] Redirect 1: retired paths, ordered first (2026-12-08: `/favicon.png`
  301 to `https://cloudcdn.pro/uon/v1/logos/uon.png` from the site's
  `_redirects`, seen in `wrangler dev`.)
- [ ] Redirect 2: www to apex, one hop, both schemes. Pending: owner zone
  script (2026-12-08: `http://www.uon.me/?q=1` 301 to
  `https://www.uon.me/?q=1`, a second hop to the apex.)
- [ ] Redirect 3: /index.html to directory. Pending: owner zone script.
- [ ] Redirect 4: trailing slash. Pending: owner zone script.
- [ ] Security headers rule, CSP covering every third-party host (the
  pages use only cloudcdn.pro, for images). Pending: owner zone script.
- [ ] Cache rule for fingerprinted assets. Pending: owner zone script.
- [ ] WAF managed rules and the scanner/method block rule. Pending: owner
  zone script.
- [ ] Rate limit, log read after one week. Pending: owner zone script.
- [ ] Bot Fight Mode off, no AI-crawler block, Email Obfuscation off.
  Pending: owner zone script.
- [ ] security.txt: Contact, Policy, Expires. Pending: owner zone script.
  The build publishes `/.well-known/security.txt` and `/security.txt`
  (Contact the uon advisory form, Expires 2027-12-01, Policy, Canonical,
  Preferred-Languages), but on 2026-12-08 Cloudflare's managed
  security.txt answers `/.well-known/security.txt` first, with a mail
  address; `zone-uon.sh` step C turns it off.

## 3. Build

- [x] ssg at the latest release, pinned in mise (2026-12-08: the latest
  release redirects to v0.0.77; `mise.toml` `"cargo:ssg" = "0.0.77"`; CI
  checks the v0.0.77 musl archive against SHA-256
  4e2633b0eb55bdfeac9f585e1b1f32a8f5d4b12fcf6eaaa36593982db5a55452, which
  the downloaded release asset matched.)
- [x] Post-build script idempotent; drops unpublished outputs
  (2026-12-08: `scripts/prune-output.py` removes nested sitemaps, the
  news sitemap, CNAME, `_headers`, `.meta/`, `.ssg/`, `.ssg-cache/`,
  `.ssg-plugin-cache.json` and the empty feeds; a second run changed
  nothing.)
- [x] No development host in the output (2026-12-08: `check-seo.py`
  reported 0 problems; no `127.0.0.1` or `localhost` in the pages.)

## 4. Pages and SEO

- [x] Canonical, og:url, hreflang, sitemap and links use /x/ (2026-12-08:
  `check-seo.py`: 0 problems.)
- [x] Titles <= 60, descriptions 110 to 160, unique (2026-12-08: home
  title 50 characters, description 155; 404 description 143.)
- [x] One h1 per page (2026-12-08: one `<h1` in `index.html` and in
  `404.html`.)
- [x] noindex on 404, thank-you and retired pages; not in the sitemap
  (2026-12-08: `404.html` carries `noindex, follow`; the sitemap lists
  only `https://uon.me/`.)
- [x] JSON-LD valid (2026-12-08: `ssg audit` jsonld gate OK.)
- [x] llms.txt (2026-12-08: written by `post-build.py` from the sitemap.)
- [x] Every external link 200; forms post to real endpoints (2026-12-08:
  the GitHub links (repository, releases, README, docs/SECURITY_AND_PQC.md,
  LICENSE), sebastienrousseau.com and docs.static-site-generator.com
  were fetched; the site has no forms.) The cloudcdn.pro logo URLs are
  404 until the logo is uploaded (see the log).
- [ ] Image alt, width and height; social cards. Pending: the uon logo on
  cloudcdn.pro (`uon/v1/logos/uon.svg` and `uon.png`); the hero rune is
  inline SVG marked `aria-hidden`.

## 5. Search consoles

- [ ] Google Search Console verified; sitemap submitted; old ones
  removed. Pending: owner, after the apex cutover (a Google verification
  TXT record exists).
- [ ] Bing Webmaster Tools verified; sitemap submitted. Pending: owner.
- [ ] Ahrefs Webmaster Tools verified; site audit run. Pending: owner.
- [ ] Fixed issues sent for validation after the release. Pending: owner.

## 6. Release

- [ ] feat/v0.0.2 pull request, preview checked, merged by the owner.
  Pending: `/tmp/uon.github.io/finish-release.sh`.

## 7. Verification (live domain, after deploy)

- [ ] Every check in WEBSITE-STANDARD.md section 7 passes. Pending: the
  apex cutover.

## Log

- 2026-12-08: repository prepared locally (GitHub CLI unavailable, so
  not yet created); site built with ssg 0.0.77 on the uon theme;
  `make build` passes (contrast CLEAN, quality gate 10/10, `ssg audit`
  no error or warning, check-seo 0 problems); `wrangler dev` serves `/`
  200 and `/no-such-page` 404. uon.me still serves the library's Pages
  site (`x-github-request-id` present). The uon logo is not on
  cloudcdn.pro yet; the files to upload are in
  `/tmp/uon.github.io/cloudcdn-incoming/`.
