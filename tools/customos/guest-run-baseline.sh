#!/bin/bash
# Run only inside the dedicated build VM. No CustomOS payload is injected.
set -euo pipefail
test "$(hostname)" = customos-builder
readonly source_dir="$HOME/src/CaramOS"
readonly evidence="$HOME/evidence/baseline"
readonly iso="$HOME/linuxmint-22.3-cinnamon-64bit.iso"
readonly rootfs="$source_dir/build/squashfs"
mkdir -p "$evidence"
if [ -f "$evidence/result.txt" ]; then
    mv -- "$evidence/result.txt" "$evidence/result-$(date +%Y%m%dT%H%M%S).txt"
fi
exec > >(tee -a "$evidence/build.log") 2>&1
phase=waiting-for-mint
guard_installed=0
finish() {
    result=$?
    trap - EXIT
    printf 'phase=%s\nexit=%s\nfinished=%s\n' "$phase" "$result" "$(date --iso-8601=seconds)" > "$evidence/result.txt"
    if sudo test -f "$rootfs/var/log/customos-build-download-audit.txt"; then
        sudo cat "$rootfs/var/log/customos-build-download-audit.txt" > "$evidence/download-audit.txt"
    fi
    # These exact temporary build-tool paths are owned by this script, never distribution payload.
    if [ "$guard_installed" -eq 1 ]; then
        sudo rm -f -- "$rootfs/usr/local/bin/wget" "$rootfs/var/log/customos-build-download-audit.txt" "$rootfs/var/log/customos-download-rejected" "$rootfs/tmp/customos-download-audit.txt" "$rootfs/tmp/customos-download-rejected"
    fi
    echo "Baseline ended: phase=$phase exit=$result"
    exit "$result"
}
trap finish EXIT
for attempt in $(seq 1 180); do
    test -f "$HOME/evidence/mint-SHA256SUMS" && break
    sleep 10
done
test -f "$HOME/evidence/mint-SHA256SUMS"
(cd "$HOME" && sha256sum --check evidence/mint-SHA256SUMS)
cd "$source_dir"
test "$(git rev-parse HEAD)" = 0da43babd28467a667dfd05e55ad8fff3ac862c6
test "$(git -C packages/caramos-app-center rev-parse HEAD)" = 2ff73bb661424c253ba75f758a4896db6b18abd5
test -z "$(git status --porcelain)"
test -f "$HOME/guest-wget-guard.sh"
git rev-parse HEAD > "$evidence/source-commit.txt"
git submodule status --recursive > "$evidence/submodules.txt"
df -h / > "$evidence/disk-before.txt"
phase=prepare
sudo env CI=1 MINT_EDITION=cinnamon ./build.sh --prepare "$iso"
phase=boot-config
sudo env CI=1 MINT_EDITION=cinnamon ./build.sh --boot-only "$iso"
phase=customize
sudo test ! -e "$rootfs/usr/local/bin/wget"
sudo install -m 0755 "$HOME/guest-wget-guard.sh" "$rootfs/usr/local/bin/wget"
guard_installed=1
sudo env CI=1 MINT_EDITION=cinnamon PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin ./build.sh --customize-only "$iso"
phase=verify-download-guard
sudo test ! -e "$rootfs/var/log/customos-download-rejected"
sudo grep -Fxq 'VERIFIED Tela install.sh 9ccdd4c0b7141574dc894d6f7f060ddb9d446b2e8ba068e31ef108e9b8fba49c archive 9734020f5eb46d5f7f8c1f10165189ce1c49f583f19dc0444e3a1e69f7947c37' "$rootfs/var/log/customos-build-download-audit.txt"
sudo cat "$rootfs/var/log/customos-build-download-audit.txt" > "$evidence/download-audit.txt"
sudo rm -f -- "$rootfs/usr/local/bin/wget" "$rootfs/var/log/customos-build-download-audit.txt" "$rootfs/var/log/customos-download-rejected" "$rootfs/tmp/customos-download-audit.txt" "$rootfs/tmp/customos-download-rejected"
guard_installed=0
test -z "$(git status --porcelain)"
phase=repack
sudo env CI=1 MINT_EDITION=cinnamon ./build.sh --repack-only "$iso"
phase=verify-output
test -s CaramOS-1.5.4.5-cinnamon-amd64.iso
sha256sum CaramOS-1.5.4.5-cinnamon-amd64.iso > "$evidence/SHA256SUMS"
git status --porcelain > "$evidence/source-status-after.txt"
test ! -s "$evidence/source-status-after.txt"
df -h / > "$evidence/disk-after.txt"
phase=build-complete-runtime-not-tested
