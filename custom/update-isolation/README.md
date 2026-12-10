# CustomOS distribution update isolation — v0.1 foundation

This independently named package preserves the installed `caramos-ota` package:
its Control Center, printer helpers, input, driver and other services remain.
It is not an Update Center, snapshot engine, security sandbox or release gate PASS.

## Source basis and decisions

Audited CaramOS pin `0da43babd28467a667dfd05e55ad8fff3ac862c6`:

- `caramos_ota/cli.py` calls `stats.run_from_check` before check, self-update and
  signed GitHub App Center replacement. `auto_update.py` and `stats.py` use
  `/etc/caramos-ota/{auto-update,stats}.conf`, defaulting ON if missing/unreadable.
  Writing these files alone is insufficient isolation; this package leaves any
  personal/admin settings there intact and blocks the upstream CLI entrypoints.
- `lib/systemd/system/caramos-ota-{check,auto-update,boot-update}` and daily timer
  are guarded using package-owned drop-ins. No masks or enablement links change.
  `debian/postinst` enables check.timer; the condition still blocks activation.
- `usr/lib/systemd/user/caramos-ota-notices.*` fetches `/api/thong-bao` via
  `/usr/bin/caramos-ota-notices`; `caramos-daily-wallpaper.*` contacts upstream.
  Both are guarded along with auto-update notification; all five exact `/usr/bin`
  entrypoints are retained at `.customos-upstream` by package-owned diversions.
  Notifier autostart exits quietly. Explicit OTA/migration attempts return 78.
- `etc/apt/sources.list.d/caramos-ppa.sources` supplies more than distribution
  updates. Keep it and its scoped keyring untouched; negative priority applies
  ONLY to `caramos-ota` and `caramos-app-center`, from any origin/version, until
  reviewed CustomOS channel packages replace them. Other applications and
  Mint/Ubuntu security/base updates remain eligible. No apt holds are created.

### Desktop trigger ownership (0.1.1)

The upstream `postinst triggered` invokes `python3 -I -m
caramos_ota_update.cinnamon_patches` and the Nemo overlay generator. No upstream
configuration switch exists in these helpers. A sixth package-owned diversion
retains `cinnamon_patches.py`; a small Python adapter verifies the retained
helper's exact pinned SHA256 and root ownership/mode before executing its bytes.
Both its CLI and imported `restore(context, applied)` API filter restoration to
the already-ledger-gated lunar-calendar, password-field input privacy and tray
ordering migrations. Taskbar and CaramOS wallpaper collection restoration are
excluded, so normal Cinnamon updates cannot use this helper to restore those
upstream layout/branding changes. A changed/missing/symlink/writable retained
helper fails closed. Its upstream trigger caller logs/ignores failure rather
than preventing Cinnamon security updates.

This deliberately retains guarded writes to calendar, inputMethod and tray
files. Disabling the helper wholesale would also discard the Lotus password
privacy fix after Cinnamon replacement. The existing Cinnamon migration source
and ledger remain owned by the pinned, APT-isolated `caramos-ota`; no rewritten
migration copy or duplicate ledger is introduced. Changes to that package or its
helpers require another source review and policy version. Administrator/root
execution of migration modules directly remains outside this policy boundary.

The Nemo generator was separately inspected: it derives XML/CSS from the
currently installed Nemo library into `/var/lib/caramos-ota/nemo-menu`, with
shape checks that omit unrecognized content. It changes no CustomOS branding,
theme file or user configuration. Its existing Xsession GResource overlays and
Windows-like New/Folder menu/desktop label support are retained. Its trigger is
therefore intentionally allowed to refresh the overlays on Nemo upgrades;
disabling only generation would leave stale library-derived resources active.
Future CustomOS Nemo overlay ownership must replace both generation and session
activation together. Actual Nemo upgrade/rendering checks remain required.

Upstream notices/history remain in the source and retained original binaries.
The new implementation is GPL-3.0-or-later, Copyright 2026 CustomOS contributors.
See the repository LICENSE for the license text.

## Integration and rollback

Run `python3 -m unittest discover -s tests -v` from this directory on Linux;
`python3 build.py --output build/local-1` creates a DEB without installation.
Use a fresh output directory for another build. No root is needed.

Install into the isolated CustomOS build root OFFLINE, before running upstream
jobs or any desktop session. Reboot the disposable validation VM before enabling
network: already-running processes are not terminated, and logged-in user
systemd managers are not forcibly reloaded. Never install during an OTA/DPKG
transaction. Test post-install `apt-cache policy`/`apt-get -s upgrade`, unit
conditions and explicit CLI attempts, then capture network traffic.

Removal restores retained original binaries; ordinary package remove retains the
APT conffile until purge. Purge removes that pin too. Thus removal can reactivate
upstream timers and privacy defaults on restart. Do rollback offline, after a
verified disposable VM checkpoint and with this consequence explicitly reviewed.
Existing config files, foreign masks/diversions, user settings and APT sources
are never silently replaced. A foreign diversion or occupied backup aborts.

## Limits / NOT RUN gates

Direct root execution of retained originals, Python imports, explicit package
versions or administrator changes can bypass this policy. It is distribution
policy, not protection against root. Raw OTA migration writes can bypass other
packages' branding diversions; blocking its normal runner is necessary.
APT triggers in already-installed `caramos-ota` still run Cinnamon/Nemo patch
helpers on relevant package changes: the adapter restricts Cinnamon restoration
as described above, while the reviewed Nemo private-overlay refresh remains.
App Center app lifecycle and trusted downloads remain a separate integration.
Help/support applets and manual driver diagnostics are not removed or certified
offline by this package. Full endpoint/network audit remains required.

No runtime installed-VM, online privacy, Mint security upgrade, Control Center,
printer, input, reboot or removal acceptance is claimed here. Package build and
temporary-root tests are separate evidence in VALIDATION.md.
