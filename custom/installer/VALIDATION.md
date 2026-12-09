# Installer bridge validation

## 0.1.1 — 2026-12-10

Narrow follow-up from actual installed baseline: the inherited `/usr/lib/systemd/system/casper-md5check.service` runs `/usr/lib/casper/casper-md5check /cdrom /cdrom/md5sum.txt` without a Live condition. A new, separate persistent `customos-live-integrity-policy` package adds only `[Unit] ConditionKernelCommandLine=boot=casper` in a root-owned0644 drop-in. It remains installed when the Live-only launcher is removed. No masks, checksum-command replacement, `ConditionPathExists` or automatic start/restart/enable were added; missing checksum metadata on a genuine Live boot keeps upstream failure behavior.

Build copy `/home/builder/customos-installer-validation/revision-0.1.1`, log `../build-0.1.1.log`: native two-package build PASS; existing24 launcher regressions PASS in0.323s; both maintainer scripts pass `sh -n`. Extracted policy payload matched source byte-for-byte; control scripts inspected and only daemon-reload on configure/remove/purge. Running the actual installed builder's `systemd-analyze condition ConditionKernelCommandLine=boot=casper` returned `Conditions failed`, exit1, as expected for non-Live kernel. This evaluates the condition only, not a running casper unit.

Unsigned review artifacts under `/home/builder/customos-installer-validation/`, copied to ignored host `artifacts/packages/`:

- `customos-installer_0.1.1_all.deb`: SHA256 `a990adc48877aeee8dbb9e8e36393ddc8f2a4f5c5a717e1bdf79948d87e02047`.
- `customos-live-integrity-policy_0.1.1_all.deb`: SHA256 `d10f3e0e530016abdc258668a60f6ccc86fd036b1f427db818ec8318fe684b4a`.

No package installed or active unit changed by this task. Actual genuine Live positive condition/check execution, installed condition skip rather than failure, and package removal/update behavior remain **NOT RUN** and required before integration acceptance. The 0.1.0 history below remains intact.

Master checks after final build: Windows source SHA256 matched the packaged LF source identity `8bdd8bc80f24b08f62c8174bb254a3f06f4dd8ef29f4422f6a5c7599544772bc`; downloaded DEB independently matched `5922e01d010a433f576fc5f2c850f08cf1cbab1d25c04dfb0f8559afce9547f5`. Running this source as the ordinary builder user on the installed Ubuntu builder rejected the non-Live environment with exit1, before installer launch. No package was installed by that check.

Independent final static review found no remaining confirmed privilege-escalation blocker in this revision, while retaining explicit runtime limits: noninteractive sudo relies on the upstream Live policy/cached authentication; probe and privileged installer environments differ; X11 and user-owned cookies are not sandboxes. Actual Live normal launch, negative cases and removal remain NOT RUN. This is not security certification or release acceptance.

**NOT INTEGRATED / VM acceptance pending.** The first revision was blocked for absent Live-only enforcement and privileged GTK user configuration. The current revision corroborates `boot=casper` using overlay root/read-only squashfs, uses separate root config directories and an allowlisted privileged environment, checks literal/resolved path trust, executes the unchanged wrapper through its own interpreter and grants no NOPASSWD authorization. Current source and tests are validated below; independent review and real Live/package/removal validation remain required.

2026-12-09: headless Python unit tests executed as unprivileged `builder` in a separate directory on Ubuntu 24.04. No package installed, no guest/host system configuration changed, no UI or Ubiquity process launched by these tests. Root integration owns DEB build, sudoers validation and live VM acceptance.

Validation directory: `/home/builder/customos-installer-validation/revision-20261209`. No baseline rootfs or QA VM was touched. The suite checks valid/invalid kernel and mount evidence; non-Live refusal before sudo/probe/exec; fixed no-argument dispatch; session validation; root identity; failed GDK; caller loader/module-variable exclusion; root HOME/XDG separation; root config symlink/owner/mode rejection; and a user-owned symlink pointing at an otherwise trusted system binary. Mocked root tests never call real exec or change UID.

Run: `python3 -m unittest discover -s tests -v`.

Result: **24 tests passed** in 0.360s on Ubuntu24.04 as unprivileged builder. Native `dpkg-buildpackage -us -uc -b` completed; its test stage also passed all 24 tests in 0.347s. Source and extracted-package `visudo -cf` both parsed OK without modifying system sudoers. The earlier 12-test result is superseded. Headless/build success does not validate actual Live GTK, sudo integration, install/removal, installer completion or installed boot; those remain NOT RUN for this package.

Local unsigned review artifact: `/home/builder/customos-installer-validation/customos-installer_0.1.0_all.deb`.

- DEB SHA256: `5922e01d010a433f576fc5f2c850f08cf1cbab1d25c04dfb0f8559afce9547f5`.
- Metadata: Package `customos-installer`, Version `0.1.0`, Architecture `all`; dependencies match `debian/control`.
- Payload listing: root/root ownership, launcher0755, sudoers0440, desktop0644; no setuid/setgid entry was listed. Relative entrypoints target `launcher.py` and `../lib/customos-installer/launcher.py` as intended.
- Source and extracted payload `launcher.py` have identical LF SHA256: `8bdd8bc80f24b08f62c8174bb254a3f06f4dd8ef29f4422f6a5c7599544772bc`.
- Final test source LF SHA256: `307be11c2e645ba25635a1adc6a9798fb07550be9a43bc7df89a82377b009a77`.
- Build log: `/home/builder/customos-installer-validation/build-final.log`. Payload inspection copy: sibling `inspected-payload/`. No package installed; no baseline rootfs or QA VM touched.

The package is still **NOT INTEGRATED**. Independent final review and live-session/negative-case/package-removal tests are the next gates; artifact integrity is not a security certification.
