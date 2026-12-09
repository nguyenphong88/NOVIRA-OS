#!/bin/bash
# Execute through SSH only inside the dedicated disposable Ubuntu build VM.
set -euo pipefail
test "$(hostname)" = customos-builder || { echo 'Wrong guest hostname' >&2; exit 1; }
test "$(findmnt -n -o FSTYPE /)" = ext4 || { echo 'Expected guest ext4 root' >&2; exit 1; }
mkdir -p "$HOME/evidence" "$HOME/src"
exec > >(tee "$HOME/evidence/prepare.log") 2>&1
uname -a
df -h /
free -m
sudo apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y build-essential debhelper gettext python3 git make sudo squashfs-tools xorriso rsync wget curl isolinux syslinux-common syslinux-utils ca-certificates gnupg file fontconfig locales p7zip-full unzip
if [ ! -d "$HOME/src/CaramOS/.git" ]; then
    git -c core.autocrlf=false clone --no-checkout https://github.com/VN-Linux-Family/CaramOS.git "$HOME/src/CaramOS"
fi
cd "$HOME/src/CaramOS"
git config core.autocrlf false
git remote set-url --push origin DISABLED
git checkout --detach 0da43babd28467a667dfd05e55ad8fff3ac862c6
git submodule update --init --recursive
git -C packages/caramos-app-center remote set-url --push origin DISABLED
test "$(git -C packages/caramos-app-center rev-parse HEAD)" = 2ff73bb661424c253ba75f758a4896db6b18abd5
test -z "$(git status --porcelain)"
test -L config/includes.chroot/etc/localtime
git rev-parse HEAD > "$HOME/evidence/source-commit.txt"
git submodule status --recursive > "$HOME/evidence/submodules.txt"
dpkg-query -W > "$HOME/evidence/builder-packages.txt"
echo 'Guest dependencies and native pinned checkout ready. ISO authentication/download review gate still required.'
