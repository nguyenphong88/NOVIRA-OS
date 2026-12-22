# CaramOS build audit for CustomOS

Audit date: 2026-12-09. Scope: source inspection, not a successful build or VM test.

## Baseline identity and gate

- CaramOS commit inspected: `0da43babd28467a667dfd05e55ad8fff3ac862c6`.
- Upstream: <https://github.com/VN-Linux-Family/CaramOS>.
- `scripts/config.sh` declares Linux Mint 22.3, Cinnamon by default, amd64, CaramOS product version `1.5.4.5`, migration base `1.0.1`.
- App Center is a real Git submodule, not an embedded source snapshot. The root agent owns the pin manifest and Git setup.
- Baseline build: **BLOCKED / NOT RUN**. The observed Windows host reports WSL not installed; Docker and QEMU were not found in PATH. This is an environment blocker, not an observed CaramOS build failure.
- No custom desktop, package, hook, OTA or build-source modifications were made in this audit.

## What the build actually does

`build.sh` sources `scripts/config.sh`, `utils.sh`, `extract.sh`, `boot_config.sh`, `overlay.sh`, `customize.sh`, `ota_bootstrap.sh`, `chroot_shell.sh`, and `repack.sh`.

The full build checks root, installs missing tools, optionally installs gum, resolves the Mint ISO, mounts it read-only via loop, copies ISO content, extracts squashfs into a cache, copies that cache into the working rootfs, changes boot branding, installs APT packages, copies overlays, runs build-time hooks, builds the bundled OTA and App Center Debian packages, installs them inside the rootfs, runs bundled OTA migrations, validates required files/packages, regenerates squashfs and makes an ISO with xorriso. Successful full builds remove working rootfs/ISO trees but keep extraction caches. Build caches are keyed by edition, not source ISO digest; use a fresh dedicated baseline checkout/build directory.

Actual tree names differ from some high-level documentation: `build/squashfs` is the mutable rootfs; `build/custom` contains ISO filesystem content. Do not treat `build/custom` as the rootfs.

`scripts/repack.sh` has BIOS isolinux/GRUB and EFI branches. Their existence is source evidence only: BIOS, UEFI, Secure Boot, live desktop, installer and installed-system reboot remain untested.

## Recommended execution environment

Use an isolated Ubuntu 24.04 x86-64 VM with its own Linux ext4 filesystem, a virtual disk, network access and root restricted to the guest. Keep source, extracted rootfs and caches on that filesystem. Transfer the Windows checkout by Git clone/bundle into the guest, then check out the recorded commit and initialize pinned submodules. A Windows checkout is useful for audit but is not the rootfs workspace: Unix permissions, executable bits, ownership, symlinks and device entries must survive extraction and overlay copying.

WSL2 with source under the Linux filesystem can be evaluated after authorized host setup; it has not been tested here. Do not build directly under `/mnt/e/customOS`. Do not enable Windows features or install virtualization software without permission from the person responsible for the host.

The upstream Docker recipe uses Ubuntu 24.04, `privileged: true`, the repository mounted at `/app`, and `/dev:/dev`. It requires a functioning Linux Docker engine with loop/mount/chroot support; Docker availability alone does not prove the recipe works on Windows. A privileged container can access its Linux host's devices, so the dedicated Linux VM is the preferred boundary. No physical disk is needed for ISO build or installer QA.

Allocate approximately 80 GiB initially to the guest for checkout, Mint ISO, extraction cache, working rootfs, packages, output ISO and VM installer disk; this is a planning allowance, **not a measured minimum**. Record `df -h`, `du -sh` and peak usage during the first build. Rootfs is copied at least twice (cache and work copy), so source ISO size is not a useful disk estimate.

## Baseline commands, after environment and input verification

Run inside the dedicated Linux guest from an unmodified pinned CaramOS checkout. APT commands below affect the guest only.

```bash
sudo apt-get update
sudo apt-get install -y build-essential debhelper gettext python3 git make sudo \
  squashfs-tools xorriso rsync wget curl isolinux syslinux-common syslinux-utils \
  ca-certificates gnupg file fontconfig locales p7zip-full unzip
mkdir -p artifacts/baseline
git rev-parse HEAD > artifacts/baseline/source-commit.txt
git submodule status --recursive > artifacts/baseline/submodules.txt
df -h . > artifacts/baseline/disk-before.txt
set -o pipefail
sudo env CI=1 MINT_EDITION=cinnamon ./build.sh ./linuxmint-22.3-cinnamon-64bit.iso \
  2>&1 | tee artifacts/baseline/build.log
sha256sum CaramOS-1.5.4.5-cinnamon-amd64.iso > artifacts/baseline/SHA256SUMS
df -h . > artifacts/baseline/disk-after.txt
```

`CI=1` skips optional installation of the external gum APT repository. This is a supported environment setting, not a source change. `./build.sh` without `--release` makes the upstream dev lz4 baseline. For an xz baseline without stamping/changing sources use `sudo env CI=1 MINT_EDITION=cinnamon ./build.sh --release <verified-mint-iso>` and save a separate log/output; `make release VERSION=...` deliberately stamps package/version sources and is unsuitable for an immutable initial baseline. `make build ISO=...` is the upstream wrapper for the dev command.

Stop on a nonzero build exit; a checksum must not be presented as a passing build when no output was produced. Preserve a copy of the build log outside the checkout before any upstream clean command: `--clean` deletes root-level `*.log` and output ISOs. Do not run upstream clean commands on the Windows host.

## Supply chain findings requiring action before release

1. **Mint ISO authentication is absent from `resolve_iso`.** `scripts/utils.sh` accepts an existing file or downloads with wget; it does not verify SHA256 or an official signature. Before using the ISO, obtain Mint's official checksum and signed checksum file, verify the signature with an independently authenticated Mint signing-key fingerprint, then verify the exact Cinnamon ISO hash. Save URLs, files, signer fingerprint and verification output. This can be done externally while keeping baseline source unchanged. Verification has not been performed in this audit.
2. **Pinning the root repository does not pin the whole build.** Hooks `0100` and `0170` fetch mutable `master.zip` archives (Tela icons, Be Vietnam Pro and Cinnamon spices) and shallow-clone theme HEADs. Bibata uses a versioned download, but hook code does not verify a checksum. Capture exact downloaded commits/digests for baseline; before CustomOS release replace mutable inputs with reviewed pinned assets or a verified cache. Do not execute downloaded Cinnamon/Nemo code until reviewed.
3. **Lotus repository trust bootstrap needs review.** Hook `0150` downloads the Lotus public key over HTTPS and configures an APT source; the hook does not independently verify its fingerprint. Record the expected fingerprint and package versions before release.
4. **APT inputs remain mutable.** The Docker base tag `ubuntu:24.04`, its `apt-get upgrade`, guest repositories and CaramOS PPA package versions are not locked by the root commit. `customize.sh` replaces Ubuntu HTTP mirrors with BizFly; normal APT repository-signature checks still apply. Record `apt-cache policy`, installed package manifest, sources and key fingerprints rather than claiming reproducibility.
5. **Bundled OTA is part of ISO construction.** `scripts/ota_bootstrap.sh` builds local `caramos-ota` and App Center, runs OTA dry-run and real migration from `1.0.1` to bundled product metadata, and verifies Cinnamenu patches. Required fastfetch and Cinnamon fcitx5-modules come from the CaramOS PPA. An offline build is not currently established.
6. **The baseline ISO retains upstream update behavior.** `packages/caramos-ota/debian/postinst` enables `caramos-ota-check.timer`; package triggers can reapply Cinnamon/Nemo patches. CustomOS must audit and isolate this channel before shipping custom configuration. Preserve Mint/Ubuntu security updates. The baseline must remain identifiable as unmodified CaramOS and should be tested in a snapshot VM before any upstream update. No claim of OTA isolation is made.
7. **Proprietary font consent logic exists.** `utils.sh` and `customize.sh` preseed acceptance for `ttf-mscorefonts-installer`, even though current `config/packages.txt` does not request that package. Do not treat this as approved redistribution of Microsoft fonts. Inventory final ISO fonts and licenses. Hook `0100` already removes LibreOffice packages, so inspect the actual final package manifest before adding duplicate removal work.
8. **Not all scripts belong to the OS build.** `scripts/check-claude-endpoint-compat.sh` is an external endpoint/credential probe, not sourced by `build.sh`. It can read a user's Claude configuration and send paid requests. Do not execute it as an OS check.
9. **Cleanup must remain inside the dedicated guest.** `extract.sh` attempts unmounts with ignored errors before deleting work trees; `repack.sh` deletes virtual-directory contents after `umount_chroot`, which itself allows lazy unmount fallback. `safe_remove_work_dirs` searches `/proc/mounts` using the relative default `./build` path, whereas mount entries normally contain absolute paths. Do not rely on that guard as the isolation boundary. Give the guest only project virtual disks and no physical-device passthrough; review/harden mount checks before broader developer use.

## CI and source/documentation drift

`.github/workflows/build.yml` uses Ubuntu 24.04, both Cinnamon and Xfce, builds on push/PR, creates SHA256SUMS, and publishes only on version tags. Its release path uploads to R2/SourceForge and creates a GitHub Release. CustomOS v0.1 must use Cinnamon only and must not trigger these publishing paths. No workflow was triggered in this audit.

Other inspected workflow roles: weekly captdriver/fcitx5 checks can create issues; Veyon workflow checks/builds newer releases and reports issues; R2 and SourceForge workflows handle external uploads. These are upstream automation, not authorization to publish or communicate for CustomOS.

Some contributing examples say `make release` without a version, while the actual Makefile requires `VERSION`. Prefer the inspected Makefile and source behavior. Documentation's generalized rootfs paths are also stale as described above.

## Remaining checks

| Check | State |
| --- | --- |
| Source build architecture reviewed | DONE (static source inspection) |
| Linux build environment provisioned | BLOCKED (host permission/setup needed) |
| Mint ISO authenticated | NOT RUN |
| Baseline CaramOS ISO build | BLOCKED |
| Build log / generated ISO / SHA256SUMS | NOT PRODUCED |
| BIOS and UEFI boot, live desktop | NOT RUN |
| Installer into virtual disk and reboot | NOT RUN |
| 4 GiB guest RAM/CPU benchmark | NOT RUN |
| Real hardware behavior | NOT RUN |

Next step: establish the isolated Linux environment, transfer the pinned checkout onto its Linux filesystem, authenticate the Mint Cinnamon ISO and execute the logged dev baseline command above. Resolve build failures before desktop/App Center customization.
