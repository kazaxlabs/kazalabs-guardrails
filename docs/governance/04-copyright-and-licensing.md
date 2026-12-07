# 04 · Copyright, Open-Source Licensing & Attribution

> *Engineering reference only — not legal advice.*

## Licence-Gated Redistribution Rules
Every third-party skill, script, or dataset redistributed in a repository must pass an automated ledger check before packaging:

| Licence Class | Policy | Required Action |
| :--- | :--- | :--- |
| **Permissive (`MIT`, `Apache-2.0`, `BSD-3-Clause`, `ISC`)** | Cleared for redistribution & adaptation | Preserve upstream copyright notice, licence text, and attribution in `NOTICE.md`. |
| **Content Attribution (`CC BY 4.0`)** | Cleared for skill prose/docs | Include `LICENSE-CONTENT`, credit upstream author & repo URL, and note modifications. |
| **Copyleft (`GPL`, `AGPL`, `CC BY-SA`)** | Restricted — do not mix into permissive code | Exclude from permissive kits or isolate strictly under matching licence terms. |
| **Non-Commercial / Source-Available / `Unknown` (`needs-review`)** | **Blocked by default** | Never redistribute until upstream clarifies an open licence. |

## Upstream Adaptation & PR Etiquette
- Record exact upstream repo URLs, paths, and commit SHAs in `NOTICE.md` and `README.md`.
- Keep KazaLabs edits cleanly separated on documented branches so upstream maintainers can inspect, cherry-pick, or request removal easily.
- Never claim upstream work as original authorship; quote upstream licences verbatim.
