# Ubiquity launch/reboot source audit

2026-12-09, read-only investigation. Source examined only in the completed builder rootfs/cache via SSH 58222. The debug/live VM on 58224 was not touched. No script, package, rootfs, target disk or main status file was changed. This document identifies a concrete inherited early-reboot path and distinguishes it from an as-yet-unconfirmed graphical environment failure.

## Observed symptom and limits

We reproduced the issue by launching `DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus gtk-launch ubiquity` from the live serial shell. Local `artifacts/qa/baseline-bios-serial.log` around lines 1951–1990 shows live user `caram` UID 1000, `.Xauthority` present, `gtk-launch` returning `LAUNCH_EXIT=0`, then a root broadcast saying the system will reboot. The test report records no installer window, no panic/segfault, and an unchanged blank 64 GiB target qcow2 (197632 bytes). The launcher exit is asynchronous dispatch success, **not installation success**. Disk contents were not independently modified or inspected by this source audit.

## Actual command chain

1. Built `/usr/share/applications/ubiquity.desktop` executes:

   ```text
   sudo --preserve-env=DBUS_SESSION_BUS_ADDRESS,XDG_DATA_DIRS,XDG_RUNTIME_DIR,GTK_THEME sh -c 'WEBKIT_DISABLE_COMPOSITING_MODE=1 ubiquity gtk_ui'
   ```

2. No `/usr/local/bin/ubiquity` shadow exists in the completed rootfs. `/usr/bin/ubiquity` is the original Python privilege wrapper. For UID 0 it chooses `/usr/lib/ubiquity/bin/ubiquity gtk_ui`, normally wrapped by `/usr/lib/udisks2/udisks2-inhibit`. The latter creates temporary udev ignore rules, runs the command and cleans them on exit; it has no reboot command.
3. The inner Python launcher imports the GTK frontend and calls `ui.Wizard(distro)` before `wizard.run()`. It redirects stderr into `/var/log/installer/debug` before frontend construction. `BaseFrontend.__init__` at `/usr/lib/ubiquity/ubiquity/frontend/base.py:110` drops privileges to the invoking user for the frontend.
4. **Before the installer window is built**, `/usr/lib/ubiquity/ubiquity/frontend/gtk_ui.py:264–271` creates a busy cursor using `Gdk.Cursor.new(Gdk.CursorType.WATCH)`. A bare `except:` calls `self.do_reboot()` immediately. The inherited comment explicitly says that if Gdk cannot work, it reboots rather than crashing, referring to <https://github.com/linuxmint/ubiquity/issues/102>. This audit read the comment locally; the linked issue's current contents were not independently used as evidence.
5. `gtk_ui.py:1536–1544` implements `do_reboot` using `misc.execute_root('sh', '-c', 'if ! service display-manager status; then killall Xorg; while pidof X; do sleep 0.5; done; fi; reboot')`. `misc.execute_root` raises privileges for command execution. This is a normal privileged reboot, matching the observed orderly system shutdown.

There is also a separate expected post-install reboot path: inner launcher `install()` calls `wizard.do_reboot()` only when `wizard.run()` returns 10. That is different from the constructor exception path and cannot be inferred from `gtk-launch` exit 0. The unchanged blank target and absence of any wizard are consistent with the constructor path, not completed installation.

## Inherited code versus CaramOS changes

Compared retained original Mint `build/cache` files with completed `build/squashfs`; all three are byte-identical:

| File | SHA256 (same original and built) |
| --- | --- |
| `/usr/bin/ubiquity` | `5819ac97c623085d08e55c08afc12e7d70be98795e603b27807bea165fad0b1b` |
| `/usr/lib/ubiquity/bin/ubiquity` | `6b1e2d2d611da8a978d1a8e37ddd11a5d1df1ef7499b6be4c78d2290f912dc95` |
| `/usr/lib/ubiquity/ubiquity/frontend/gtk_ui.py` | `569f652f042fd212989be7858fcfaa7b202afbf04e2fbbe5a67d0d22a28b48bc` |

The actual Ubiquity version is `24.04.3+mint19`. Hook `0250-ubiquity-fixes.hook.chroot` patches a missing D-Bus `ActiveState` in the readiness-sound callback (`misc.py`) and insufficient-space partition UI sizing (`gtkwidgets.py` and `ubi-partman.py`). It does not edit the cursor exception or reboot branch. Hook `0100` creates the desktop entry above. `/usr/bin/ubiquity-mint`, seen as an existing process in the serial log, only sleeps 60 seconds and kills live-session screensavers; it does not reboot.

## Finding and next diagnostic gate

**Confirmed source mechanism:** inherited Mint GTK frontend can reboot immediately on a cursor-construction exception before showing any window. The actual exception and graphical-session trigger have **not yet been captured**, so this report does not assert that a specific DISPLAY, XAUTHORITY, D-Bus, GTK theme, rendering or privilege defect is proven. Missing/incorrect graphical environment is a leading hypothesis, especially for serial-session launch, but is not a tested root cause.

We should capture `/var/log/installer/debug` before any further reboot and run a minimal non-installer GI probe in both the live desktop user's actual environment and the exact sudo environment. The probe should print `Gdk.Display.get_default()` and attempt `Gdk.Cursor.new(Gdk.CursorType.WATCH)` with traceback, without constructing Ubiquity Wizard or invoking any reboot method. Record actual DISPLAY, XAUTHORITY, HOME, UID/EUID, SUDO_UID, XDG_RUNTIME_DIR and relevant backend settings, avoiding secret/cookie contents. Compare against the environment of the running Cinnamon session; a serial shell is not automatically that session.

If needed, use a disposable diagnostic copy of the GTK frontend to replace only that reboot-on-exception branch with traceback and explicit abort; preserve the original ISO and identify the copy as diagnostic. No such patch is made or authorized by this audit. Do not work around display authentication using blanket `xhost +`, and do not infer installer acceptance merely from a successful GI probe. Once the trigger is identified, test normal desktop launch, invalid-display graceful failure, wizard rendering, virtual-disk installation and installed boot separately.

The stale package manifest issue is documented independently in [customos-manifest-audit.md](customos-manifest-audit.md); it does not explain this pre-window cursor/reboot path.

## Status

- Launcher, PATH shadow, original-vs-built source, hook and reboot-path inspection: performed.
- Serial reproduction log excerpt: read; runtime behavior reported during integration.
- Exact Gdk exception, graphical environment cause and corrected-launch validation: pending.
- Installer and installed-system acceptance: not established by this audit.
