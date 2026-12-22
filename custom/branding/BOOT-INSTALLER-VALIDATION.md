# Boot and installer display branding: bounded handoff

Historical results below. For the post-Preview 9 EFI and Casper changes see
[dev27 validation](../../docs/compatibility/novira-efi.md). No existing boot
entry is migrated by the image builder.

Runtime `0.1.4~dev1` and Live `0.1.1~dev1` are built and statically tested;
they are **not integrated into a tested ISO** at this checkpoint. Preserve the
runtime 0.1.3 first-login wallpaper fix and its reversible diversion.

## Changes

- Runtime changes only Mint `DESCRIPTION` and `GRUB_TITLE`, plus the known
  `/etc/issue` display prefix. Compatibility IDs, Mint release/codename,
  desktop/toolkit and upstream URLs remain unchanged. These files use the
  existing checked, reversible diversion mechanism.
- An independently named installed GRUB theme reuses the inspected upstream
  layout and comments, with generated CustomOS background and central accent.
  The existing own GRUB drop-in selects it only when the inherited CaramOS
  theme is selected; foreign or explicitly empty themes are preserved.
  Kernel arguments and EFI paths are unchanged.
- Live owns `49customos_root_label`, generated only from the verified original
  hook SHA256 `4a1f8b00c8afbc4a0d7af7a114bbff2f70c30a82f394ef07598d8e8b9322d194`.
  It runs before original `50caramos_root_label`, labels only empty EXT4/GPT
  names, preserves existing labels and removes its target copy. Original 50
  is neither diverted nor owned by this package. Product names exceeding the
  EXT4 16-byte label limit are refused at build time.

## Verification

PASS: Linux Python 3.12 unittest discovery, **24 tests in 15.073 seconds**.
Evidence: `build/boot-final/tests-final.log`. Tests build temporary package
trees, check diverted metadata and theme selection, and exercise label hooks
with command stand-ins copied/adapted from the actual upstream test suite.
No physical or virtual disk was modified by these tests.

The six new label tests cover blank GPT labels with original 50 running after
49, preservation of user labels, an empty GPT partition name alongside a
personal filesystem label, MBR filesystem-only naming, no mounted target,
and invalid source/name refusal. The test name mentioning LVM does not supply
an LVM scenario; LVM behavior is not independently validated here. The first
run exposed a non-stateful inherited `blkid` stand-in; the stand-in was fixed
to return the label written by 49, and the final complete suite passed.

Inspected baseline `10_linux`, `grub-mkconfig` and `grub-mkconfig_lib` hashes
match the installed dev2 evidence supplied by the coordinator. Their inspected
title path derives from `GRUB_DISTRIBUTOR`; the installed dev2 discrepancy
(CaramOS title with CustomOS class) is still unresolved. Searches in the
inspected Ubiquity/grub-installer/GRUB paths did not identify a consumer of
Mint `GRUB_TITLE`. Changing display metadata does **not** establish that the
installed GRUB title is fixed. Do not patch GRUB core based on this hypothesis.

NOT RUN with these package versions: actual installer execution, installed
root/partition labels, regenerated installed GRUB title/theme, reboot, TTY
display and Plymouth visual verification. Coordinator retains these VM gates.
EFI `caramos` path/name remains deliberately unchanged for compatibility.

## Artifacts and continuation

Local ignored artifacts under `custom/branding/build/boot-final/`:

| Package | SHA256 |
| --- | --- |
| `customos-branding-runtime_0.1.4~dev1_all.deb` | `4da134235512a99e91483c015da0f712d673724997c57a97c69a873a6d388bc5` |
| `customos-branding-live_0.1.1~dev1_all.deb` | `823f45bfa3e16a6e6ac5105fd95cfc0457ea6492889df92bd489b6fd838de23a` |

Host hashes independently match guest SHA256. Guest build and final log are
under `/home/builder/customos-branding-boot-final/`; source is in
`revision1/custom/branding/`, output in its `build/runtime/` and `build/live/`.
No staged rootfs/native checkout installation was performed during this check.

Next coordinator step: review the three source/test changes and this report,
checkpoint them, then integrate only when sufficient quota exists for a full
installer/reboot test. Use the existing isolated package integration process
and its initramfs/GRUB triggers; do not run them on the host. To diagnose the
title discrepancy, capture actual guest `grub-mkconfig` tracing into a temporary
output before changing core scripts. Keep all unexecuted gates NOT RUN.

Files frozen after the hashes above; no push, commit, VM or host changes.

## Live0.1.2 GPT cache fix â€” Linux validation

Actual25 Linux tests PASS in15.878s, including stale lsblk partition metadata, personal-label preservation and real temporary-root DPKG restore/purge after the installer consumed its copied hook/backup. Live0.1.2DEB SHA25613d3a2f0cf0b9cb41b89ff7751ce740136e0b70f3343dda3fa99a91a20496087 matchedWindows/guest. Artifact/log custom/branding/build/label-cache-fix/.

This supersedes the49+50 approach: only a source-checked/diverted50 is active; .customos-upstream preserved inLive is excluded by Ubiquity's no-dot executable hook rule. Adapter removes its copy plus copiedbackup only ininstallerTARGET; Livepackagepurge thencannotrestoreoldunownedhook. No installeddev4partition waschanged. Dev5 build/integration inprogress; freshVMresultNOTRUN. Runtime0.1.4 unchanged.

Correction to earlier EFI claim: freshdev4UEFIentry/pathobservedCustomOS/EFI/customos/shimx64.efi, notcaramos. Existingdev2EFI/caramos wasnotmigrated. Keep OScompatibilityID/version asqueried; EFIupgrade/rollbackacrossnames remainsNOTRUN. RawGRUBtitleCustomOSGNU/Linux versusactualdisplayCustomOS0.1PreviewCinnamon bothobserved; do notassertanunverifiedsourceconsumer.
