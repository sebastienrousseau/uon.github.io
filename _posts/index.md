---
title: "uon | Passwordless FIDO2 Terminal & Zero-Trust SSH"
description: "uon runs a remote command only after a fresh FIDO2 approval: signed by your hardware key, verified on the target over SSH, run by a least-privilege broker."
keywords: "uon, SSH, FIDO2, WebAuthn, passkey, Zero-Trust, Zero Standing Privilege, ForceCommand"
author: "Sebastien Rousseau"
date: "2026-12-08"
layout: "index"
language: "en-GB"
hreflang: "en"
locale: "en_GB"
url: "https://uon.me/"
permalink: "https://uon.me/"
name: "uon"
short_name: "uon"
schema: "page"
changefreq: "weekly"
news_publication_date: "2026-12-08"
eyebrow: "FIDO2-signed remote command execution"
headline: "uon: Zero-Trust Terminal Execution"
subtitle: "Every remote command waits for a fresh FIDO2 approval."
last_reviewed: "2026-12-08"
banner_alt: "uon logo: the rune mark"
item_pub_date: "Tue, 08 Dec 2026 08:00:00 +0000"
last_build_date: "Tue, 08 Dec 2026 08:00:00 +0000"
robots: "index, follow"
---
uon installs from source with pip on Python 3.12 or newer, on macOS,
Linux and WSL. On each Linux target, one script installs the verifier
and the broker, hooks `authorized_keys` and hardens `sshd_config`, with
an `sshd -t` check that restores the backup if the new configuration
fails to validate.
