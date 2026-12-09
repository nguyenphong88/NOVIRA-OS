# CustomOS installer session bridge

Standalone `customos-installer` Debian package, added only after the original CaramOS baseline build. It reuses `/usr/bin/ubiquity gtk_ui`; it does not fork Ubiquity, implement partitioning or contain reboot commands.

Why: the inherited Mint GTK frontend catches an early GDK cursor-construction exception and immediately calls a privileged reboot. Actual live probes confirmed that serial-session launch with DISPLAY but missing XAUTHORITY failed under sudo (`HOME=/root`, default display None, cursor TypeError); explicit live user's Xauthority allowed the original wizard to open. The actual Cinnamon session already carried XAUTHORITY. The earlier GUI launch's exact cause remains uncertain. This bridge is a bounded preflight improvement, not proof that every original launch was broken or that installer acceptance is complete.

The user entry validates a local X11 display, existing XAUTHORITY or LightDM `~/.Xauthority`, current-user ownership, regular/non-symlink/readable cookie with no world access or group write, and the current user's private runtime directory/D-Bus socket. Invalid sessions show a Vietnamese GTK error when possible, otherwise stderr. No root action is taken when session validation fails. No `xhost` relaxation is used.

Only `%sudo` users may invoke one fixed, no-argument root bridge using command-scoped sudoers. The bridge runs Python isolated (`-I`), verifies root-owned non-group/world-writable launcher/installer code and ancestors, validates SUDO identity against passwd, constructs a fresh environment rather than trusting Python/loader/GTK module paths, preserves the verified graphical session and sets HOME to the invoking user. It runs a GDK initialization/cursor probe as that unprivileged user before starting original Ubiquity; failure/timeout aborts. It does not store or log cookie contents or passwords. Original Ubiquity can still reboot through its own code; passing a probe is not a guarantee against a later session failure/race. No security sandbox is claimed.

## Build and test on Linux

From this directory, with existing Debian build tools:

```bash
python3 -m unittest discover -s tests -v
chmod +x debian/rules
dpkg-buildpackage -us -uc -b
```

Use a native Linux checkout to retain symlinks/executable metadata. `debian/rules` installs the Python payload executable and creates fixed symlink entry points; source files need not be executable on the Windows checkout. Package build dependencies are declared in `debian/control`. The generated package is a local review artifact, not a signed repository release.

## Post-baseline integration owned by master

1. Review source/tests and build package in the dedicated Linux builder; validate sudoers syntax with `visudo -cf` and inspect package ownership/modes/symlink targets. Do not install this on the Windows host.
2. Install only into a disposable CustomOS live rootfs/VM after successful baseline. Select `customos-installer.desktop` as the live installer shortcut via a separate reviewed integration change. This package intentionally does not overwrite upstream's `ubiquity.desktop` or system source. Avoid exposing two confusing installer shortcuts in the final live UI.
3. Test normal actual Cinnamon launch; explicit and fallback XAUTHORITY; absent/invalid display, wrong-owner/world-readable/symlink cookie; malformed runtime/bus; GDK failure; sudo argument restrictions. Negative cases must not run Ubiquity or reboot. A valid session should show the unmodified wizard.
4. Complete virtual-disk install/reboot acceptance separately and verify package removal from installed target as a **live-only** component. Add its package name to a reviewed installer removal policy; do not overwrite the existing manifest-remove list. Do not grant no-password installation privileges in the installed desktop accidentally.
5. Verify baseline manifest regeneration separately; regenerate final full package inventory after installing this package. Preserve upstream attribution and source changes ledger. No publish/push or physical-disk operation is authorized.

No runtime PASS is asserted by this source package. Headless tests are validation/security regression checks; actual VM wizard, sudoers and installation tests are required before integration acceptance.
# DRAFT integration status

Not integrated or release-ready. Security review blocked the initial revision. Master added live-only/root-config/path hardening and removed the package NOPASSWD rule, but only syntax checks cover that final revision. Re-run and extend Linux tests, validate sudoers and perform independent review/VM tests before enabling or packaging. The original 12-test result is historical, not final-code acceptance. Preserve the original installer artifact and see VALIDATION.md.

