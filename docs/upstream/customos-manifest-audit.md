# Built ISO package manifest audit

Read-only audit on builder SSH port 58222, 2026-12-09. No debug/live VM, source, code, rootfs or project status documents were changed. ISO inspected: `CaramOS-1.5.4.5-cinnamon-amd64.iso`, SHA256 `dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91`. Baseline build success and BIOS Live Cinnamon were reported separately; this audit independently checks package metadata, not installer acceptance.

## Verified mismatch

Read `/var/lib/dpkg/status` from both retained `build/squashfs` and the packed `build/custom/casper/filesystem.squashfs` using `unsquashfs -cat`; installed-package maps agree exactly. Multi-Arch `same` package names retain `:architecture`. Packages count only when the final DPKG status word is `installed` (2066 entries).

Read `casper/filesystem.manifest` directly from the actual ISO using `7z e -so`, and compare it with retained ISO tree and original authenticated Mint ISO. Both manifest and removal list are unchanged from Mint 22.3:

| Item | Actual observation |
| --- | --- |
| Installed packages in final packed DPKG | 2066 |
| ISO manifest entries | 2005 |
| Installed entries missing from manifest | 104 |
| Manifest entries absent from installed DPKG | 43 |
| Shared names with different versions | 10 |
| Stale LibreOffice manifest entries | 36 |
| Actual installed LibreOffice packages | 0; `libreoffice-common` is absent from packed status |
| `filesystem.manifest` SHA256 | `f1bc9b3661365f4d0e6fecc19aba043e75569ab2ff88395b82bdc840dc5f9a36` |
| `filesystem.manifest-remove` SHA256 | `82f08134d51095444fdcf061447e12c9d1203fa30e7f3c8004ee886b89418f0d` (2243 bytes) |
| `filesystem.manifest-desktop` | Not present in retained ISO tree; no bytes extracted from ISO |

Missing entries include `caramos-app-center 1.2.0`, `caramos-ota 1.5.4.5-0caramos1`, `fastfetch 2.71.0-0caramos1`, `fcitx5 5.1.7-1build3+caramos1`, `fcitx5-lotus 7.1.0-1`, all installed GTK/Qt fcitx5 frontends and `fcitx5-modules:amd64 5.1.7-1build3+caramos1`. Stale LibreOffice entries list the original `4:24.2.7-0ubuntu0.24.04.4`. Shared-name version drift affects ca-certificates, curl, libcurl3t64-gnutls, libcurl4t64, libgtk-4-1, libgtk-4-common, liblzma5, power-profiles-daemon, wget and xz-utils.

Cause: pinned `scripts/extract.sh` copies original Mint ISO metadata; `scripts/repack.sh:50` updates `filesystem.size` and later `md5sum.txt`, but never regenerates package manifests. A checksum correctly describes these stale metadata bytes; it does not establish their semantic correctness.

## Actual installer and live semantics

Inspected the installed source inside the built rootfs: Ubiquity `24.04.3+mint19`, Casper `1.498`.

- `/usr/share/ubiquity/install.py:211` (`generate_blacklist`) and `/usr/share/ubiquity/plugininstall.py:1524` (`remove_extras`) prefer `filesystem.manifest-remove` when it and full manifest exist. That file is a package-name removal policy, not a full name/version inventory. They strip architecture suffixes when constructing removal sets. Dependencies, explicitly installed keep-packages, bootloader selection, minimal-install selection and package maintainer-script handling further constrain removal.
- The legacy fallback uses `filesystem.manifest-desktop` as the **keep** inventory and subtracts it from the full live manifest to determine removals. Replacing an absent desktop manifest with a casually filtered list can therefore change installer semantics. The two files must not be regenerated identically or confused with the explicit remove list.
- `install.py:356` clones the actual live source filesystem using `os.walk(self.source)`, excluding its calculated blacklist; `filesystem.size` is progress accounting. It does not install every package named by the full manifest. `plugininstall.py` removes extras from the installed target afterward.
- `/usr/share/initramfs-tools/scripts/casper:139` mounts squashfs images; the inspected Casper boot script does not use `filesystem.manifest` to install packages. Package presence in Live Desktop follows squashfs/live overlay, not this text list.

Therefore the stale LibreOffice lines do **not by themselves reinstall LibreOffice**, and missing Fcitx5 entries do **not by themselves omit the actual installed input framework** from the target. Under this ISO's explicit removal-list path, the computed difference is driven by preserved `manifest-remove`; the full live-package set is read, but the normal difference is the explicit remove set. Inventory reporting is nevertheless wrong and the legacy fallback would become incorrect if a desktop list were later added/used without deliberate handling. Dependency/removal/runtime installer behavior must still be verified with an actual virtual-disk install; this static finding is not an installer PASS or proof that installation necessarily fails.

## Required fix design before CustomOS release

1. After all APT/hooks/OTA migrations and temporary-tool removal, regenerate `filesystem.manifest` atomically from the final rootfs DPKG installed state, including exact versions and correct multiarch naming, with deterministic locale/sort. Exclude residual-config/unpacked/non-installed stanzas. Use DPKG query/status inside the Linux environment, not package guesses.
2. Preserve `filesystem.manifest-remove` byte-for-byte initially; it is upstream live-only removal policy and contains installer/language/boot packages. Do not derive it as all missing names, all added names, or copy full inventory into it. New changes to removal policy need explicit source/dependency review. Absent packages in the policy can remain harmless policy references; do not silently remove items merely because an application was purged.
3. If an upstream edition actually supplies `filesystem.manifest-desktop`, preserve its **keep-policy intent**: record original full-minus-desktop removal set before customization, then derive a new desktop inventory from final installed inventory minus that reviewed live-only set. Do not introduce a desktop file for this Cinnamon baseline without a reason, and do not let newly added required CustomOS packages become implicit removals. Audit `filesystem.manifest-minimal-remove` separately if used.
4. Write metadata before ISO `md5sum.txt` regeneration and xorriso; generate ISO SHA256 afterward. Never retroactively call the unchanged baseline fixed. Record this as a justified build metadata divergence for the future CustomOS branch, retaining the original ISO/evidence.

## Verification required for implementation

| Check | Status in this audit |
| --- | --- |
| Final DPKG vs old ISO manifest comparison | EXECUTED: mismatch confirmed above |
| Original Mint metadata identity | EXECUTED: both full/removal hashes match original |
| Packed rootfs vs retained rootfs installed map | EXECUTED: exact equality |
| Patched metadata generation test | NOT RUN; no code changed |
| Fresh ISO manifest equals final installed map exactly | REQUIRED after fix |
| Removal policy digest unchanged; absent desktop file stays absent | REQUIRED after fix |
| Repeated repack generates deterministic metadata; wrong/residual status cannot enter full inventory | REQUIRED after fix |
| All manifest hashes covered by regenerated ISO md5sum; final SHA256 recorded | REQUIRED after fix |
| VM install/reboot with Fcitx5/Lotus/CaramOS packages retained; live-only installer packages removed; no LibreOffice returned | REQUIRED, requires runtime testing during integration |
| Legacy desktop/minimal-policy fixture for an edition that actually uses it | REQUIRED if that path is supported |

This report does not authorize modifications to upstream source or physical disks. Only this audit document was written.
