# CustomOS installer session bridge

## 0.1.1 persistent Live-integrity policy

The same source builds a separate `customos-live-integrity-policy` binary package containing a systemd drop-in for the inherited `casper-md5check.service`: `ConditionKernelCommandLine=boot=casper`. Keep this small policy installed on the disk target even when the Live-only `customos-installer` package is removed. It does not replace the original checksum command, mask the unit, or add an existence condition that could silently skip a genuine Live integrity failure. Configure/remove/purge only reload systemd unit definitions; no service is started/restarted/enabled. Actual Live and installed service behavior still requires testing in the integration VM. See the 0.1.1 entry in VALIDATION.md.

Standalone `customos-installer` Debian package, added only after the original CaramOS baseline build. It reuses `/usr/bin/ubiquity gtk_ui`; it does not fork Ubiquity, implement partitioning or contain reboot commands.

Why: the inherited Mint GTK frontend catches an early GDK cursor-construction exception and immediately calls a privileged reboot. Actual live probes confirmed that serial-session launch with DISPLAY but missing XAUTHORITY failed under sudo (`HOME=/root`, default display None, cursor TypeError); explicit live user's Xauthority allowed the original wizard to open. The actual Cinnamon session already carried XAUTHORITY. The earlier GUI launch's exact cause remains uncertain. This bridge is a bounded preflight improvement, not proof that every original launch was broken or that installer acceptance is complete.

The user entry validates a local X11 display, existing XAUTHORITY or LightDM `~/.Xauthority`, current-user ownership, regular/non-symlink/readable cookie with no world access or group write, and the current user's private runtime directory/D-Bus socket. Invalid sessions show a Vietnamese GTK error when possible, otherwise stderr. No root action is taken when session validation fails. No `xhost` relaxation is used.

Both entry points require the exact kernel `boot=casper` token, an overlay root and read-only squashfs at `/rofs`. Installed ext4 roots fail even with a casper token. Extracted USB media is supported without requiring ISO9660 at `/cdrom`.

The package adds no sudo authorization or NOPASSWD grant. Its command-scoped sudoers fragment only preserves selected session fields. The existing Live user policy must authorize the fixed no-argument root bridge; noninteractive sudo fails closed otherwise. It never asks for a password in a hidden terminal.

The bridge runs Python isolated (`-I`), checks root-owned/non-writable literal and resolved code paths/ancestors, validates SUDO identity, and constructs allowlisted environments. The GDK/cursor probe runs as the unprivileged user with cleared supplementary groups. The privileged original installer receives root HOME/config/cache/data directories and fixed X11 backend, retaining the validated cookie/runtime fields rather than caller loader/Python/GTK module variables. Existing root config paths must be real root-owned directories without group/world write. The original `/usr/bin/ubiquity` wrapper uses its own interpreter. No cookie contents/passwords are stored or logged. Cookie/session paths remain user-controlled and can race; original Ubiquity can still reboot after a later failure. X11/privileged GUI interaction and this wrapper are not security sandboxes.

## Build and test on Linux

From this directory, with existing Debian build tools:

```bash
python3 -m unittest discover -s tests -v
chmod +x debian/rules
sudo visudo -cf data/customos-installer.sudoers
dpkg-buildpackage -us -uc -b
```

Use a native Linux checkout to retain symlinks/executable metadata. `debian/rules` installs the Python payload executable and creates fixed symlink entry points; source files need not be executable on the Windows checkout. Package build dependencies are declared in `debian/control`. The generated package is a local review artifact, not a signed repository release.

## Integration after the baseline build

1. Review source/tests and build package in the dedicated Linux builder; validate sudoers syntax with `visudo -cf` and inspect package ownership/modes/symlink targets. Do not install this on the Windows host.
2. Install only into a disposable CustomOS live rootfs/VM after successful baseline. Select `customos-installer.desktop` as the live installer shortcut via a separate reviewed integration change. This package intentionally does not overwrite upstream's `ubiquity.desktop` or system source. Avoid exposing two confusing installer shortcuts in the final live UI.
3. Test normal actual Cinnamon launch; explicit and fallback XAUTHORITY; absent/invalid display, wrong-owner/world-readable/symlink cookie; malformed runtime/bus; GDK failure; sudo argument restrictions. Negative cases must not run Ubiquity or reboot. A valid session should show the unmodified wizard.
4. Complete virtual-disk install/reboot acceptance separately and verify package removal from installed target as a **live-only** component. Add its package name to a reviewed installer removal policy; do not overwrite the existing manifest-remove list. Do not grant no-password installation privileges in the installed desktop accidentally.
5. Verify baseline manifest regeneration separately; regenerate final full package inventory after installing this package. Preserve upstream attribution and source changes ledger. No publish/push or physical-disk operation is authorized.

No runtime PASS is asserted by this source package. Headless tests are validation/security regression checks; actual VM wizard, sudoers and installation tests are required before integration acceptance.
# DRAFT integration status

Not integrated or release-ready. Security review blocked the initial revision. Live mount corroboration, separated root configuration, path hardening, original wrapper exec and no authorization grant now have24 Linux headless tests PASS. Native package validation is recorded in VALIDATION.md. Independent final review and actual Live VM/package/removal tests remain required; do not infer installer/distribution acceptance. The original12-test result is historical.

