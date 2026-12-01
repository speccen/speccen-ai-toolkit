# Security package — provenance

**Applies when:** checking or updating the copied Cloudflare files in this folder.

Eleven files in this folder are verbatim copies from Cloudflare's `security-audit` skill:

| | |
|---|---|
| **Repository** | https://github.com/cloudflare/security-audit-skill |
| **Path** | `skills/security-audit/` |
| **Commit** | `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8` |
| **Licence** | MIT, "Copyright (c) 2025-2026 Cloudflare, Inc." — full text in [LICENSE-cloudflare.txt](LICENSE-cloudflare.txt) (upstream `LICENSE`, blob `6dbc9ecb3a5b9080e95b962869e8c7ab16cfdc20`) |

## Copied files

The hash is the upstream git blob SHA-1 at the commit above. A copy matches when the git blob SHA-1 of its bytes, with CRLF line ends turned into LF, equals this value.

| file | upstream git blob SHA-1 |
|---|---|
| `ATTACK-CLASSES.md` | `18a2beb4dbb554fb52b0a0293b8bd9108207f8fa` |
| `AI-AND-LLM.md` | `02ba9039eca4cec811fefc77bce0d7349b379aae` |
| `CLIENT-SIDE.md` | `8ba673e9e7e3d02f5518aa0219bcbeec7957531b` |
| `CLOUD-AND-DEPLOYMENT.md` | `5569f76c7740744aa3f60aaa89eaefe275f2e6c9` |
| `DATA-ISOLATION-AND-LIFECYCLE.md` | `0cba1fa463b62c9b0caba710a201e29c1eecd0ec` |
| `DESKTOP-MOBILE-AND-LOCAL-IPC.md` | `d6230098651bff6348d3868c11f566bfb1306e7f` |
| `MEMORY-SAFETY-AND-BINARY.md` | `86ff4920752661fc4a31a35ca4f962ace5dd5f48` |
| `PROTOCOLS-RPC-AND-MESSAGING.md` | `b04ab88f852224838fdc9683d9fcccd858b0778a` |
| `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md` | `6cbbd1e2cfa482068c8279c2f7da9db43d3f54b8` |
| `SUPPLY-CHAIN-AND-RELEASE.md` | `bf96aed0803bc07471483ab129dea86759c3e305` |
| `WEB-PROTOCOL-AND-AUTH.md` | `1a099fa575cf52a61e9a627f91b61015120fa517` |

## Not copied

Cloudflare's runtime files are not copied, because this engine is static and validates its own records: `SKILL.md`, `RECONNAISSANCE.md`, `HUNTING.md`, `VALIDATION-AND-REPORTING.md`, `report-schema.json`, `validate-findings.cjs`, `validate-coverage-ledger.cjs` and their tests. [DOMAIN.md](DOMAIN.md) quotes the parts of `SKILL.md` it uses, with credit.

## Re-sync rule

1. Never edit a copied file in place. A local rule goes in [DOMAIN.md](DOMAIN.md) or [CLASSES.md](CLASSES.md).
2. To update, pick a new upstream commit, copy the eleven files verbatim, and copy `LICENSE` to `LICENSE-cloudflare.txt`.
3. Replace the commit and every hash in this file with the values from `git ls-tree <commit> skills/security-audit/` of the upstream repository.
4. Update [CLASSES.md](CLASSES.md) when a companion adds, renames or removes a section, and check that the [DOMAIN.md](DOMAIN.md) quotes still match upstream `SKILL.md`.
5. Run the `tests/code-review` suite; its provenance test compares the copies with this table.
