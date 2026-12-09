# Decisions

- 2026-12-09: Retain original repository structure and Git history. Development branch `customos/develop`; official remote named `upstream`, push URL `DISABLED`. No origin/public fork created.
- Pin the exact inspected upstream commit `0da43babd28467a667dfd05e55ad8fff3ac862c6` (tag `ota-1.5.4.5`), with bundled App Center `2ff73bb661424c253ba75f758a4896db6b18abd5` (`v1.2.0`). This is a source pin, not a verified ISO release or signature. Latest full ISO tag seen locally is v1.5.4 at bfb5e41f3d248dddd2974432d20e976fc5288421.
- Build baseline from a fresh Linux filesystem checkout at that pin, not the Windows CRLF checkout. Windows Git has symlinks=false; symlink placeholders and executable metadata require native Linux checkout.
- Prefer portable QEMU + dedicated Ubuntu guest to changing the Windows host. WSL is absent; no Windows feature/service installation is authorized. Root is permitted only for guest build/test operations. No host /dev or physical disks are passed through.
- Preserve source unchanged for baseline; authenticate ISO outside builder, review remote installer content first, record mutable dependencies. A pinned repository alone does not make this upstream build reproducible.
- GetCraft is archived and directs users to official ArtCraft. Use the official successor, subject to actual Linux lifecycle/input/document tests. No claim of complete Office compatibility.
- CustomOS uses overlays/packages/configuration. Separate distribution/App Center update channels before any custom RC; keep Mint/Ubuntu security updates. Do not merely disable all updating.
- Retain upstream AGENTS.md content and append CustomOS rules. Owner constraints override conflicting upstream publishing/migration directions.
