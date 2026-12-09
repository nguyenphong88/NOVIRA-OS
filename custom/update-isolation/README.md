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
helpers on relevant package changes: desktop ownership needs separate review.
App Center app lifecycle and trusted downloads remain a separate integration.
Help/support applets and manual driver diagnostics are not removed or certified
offline by this package. Full endpoint/network audit remains required.

No runtime installed-VM, online privacy, Mint security upgrade, Control Center,
printer, input, reboot or removal acceptance is claimed here. Package build and
temporary-root tests are separate evidence in VALIDATION.md.
