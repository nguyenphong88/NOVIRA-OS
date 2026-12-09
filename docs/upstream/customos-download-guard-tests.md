# Download guard integration tests

Executed 2026-12-09 17:49:02 Asia/Ho_Chi_Minh on the dedicated `customos-builder` Ubuntu guest via SSH port 58222. These checks used the guest's real `/usr/bin/wget` and fetched the official Tela master ZIP twice. No stub downloader, host software installation, upstream source changes, rootfs changes or installer execution was involved.

Test implementation: `tools/customos/test-download-guard.sh`. Guard implementation: `tools/customos/guest-wget-guard.sh`. Guest evidence: `/home/builder/evidence/download-guard-tests/`. Copied project evidence: `artifacts/upstream-audit/download-guard-tests/`.

| Case | Actual result | State |
| --- | --- | --- |
| Bash syntax of tested guard | Exit 0 | PASS |
| Actual downloaded archive and installer match reviewed hashes | Exit 0; output exists; durable VERIFIED contains both expected hashes; no rejection marker | PASS |
| Separate guard copy with intentionally incorrect expected archive hash | Exit 1; downloaded output removed; durable rejection says archive SHA256 differs; no VERIFIED marker | PASS |
| Cleanup of guest `/tmp/tela-icons.zip`, temporary audit/rejection and durable audit/rejection paths after copying evidence | Independent SSH existence check printed `CLEANUP_VERIFIED` | PASS |

The accepted ZIP SHA256 was `9734020f5eb46d5f7f8c1f10165189ce1c49f583f19dc0444e3a1e69f7947c37`. The extracted installer SHA256 was `9ccdd4c0b7141574dc894d6f7f060ddb9d446b2e8ba068e31ef108e9b8fba49c`. The negative test only changed the guard's expected archive hash in a separate guest test copy; the real archive remained the same official network input.

The test ran from `/home/builder/guard-tests/`, outside `/home/builder/src/CaramOS`; it used sudo only for the fixed temporary marker/archive paths and `/var/log` writes. Test scripts and copied evidence remain available. No host or guest system wget was replaced.

Evidence files include `test.log`, `guard.sha256`, `accepted-audit.txt`, `accepted-archive.sha256`, `rejected-audit.txt`, `rejected-marker.txt`, `rejected-result.txt` and `result.txt`. This validates the acceptance/rejection path of the temporary build-tool guard. The baseline harness must still prove the guard was actually used inside the build chroot, preserve its durable evidence, reject a missing VERIFIED marker or any rejection, and remove the temporary tool and markers before repack. These tests do not demonstrate an ISO build, boot, installer operation or complete dependency reproducibility.
