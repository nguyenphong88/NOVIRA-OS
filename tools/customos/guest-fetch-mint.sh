#!/bin/bash
set -euo pipefail
test "$(hostname)" = customos-builder
cd "$HOME"
exec > >(tee "$HOME/evidence/mint-download.log") 2>&1
iso=linuxmint-22.3-cinnamon-64bit.iso
expected=a081ab202cfda17f6924128dbd2de8b63518ac0531bcfe3f1a1b88097c459bd4
# Expected digest was taken from an authenticated Mint manifest; see project verification record.
curl --fail --location --retry 2 --output "$iso.part" "https://mirrors.kernel.org/linuxmint/stable/22.3/$iso"
printf '%s  %s\n' "$expected" "$iso.part" | sha256sum --check -
mv -- "$iso.part" "$iso"
printf '%s  %s\n' "$expected" "$iso" > "$HOME/evidence/mint-SHA256SUMS"
echo 'Mint ISO checksum verified. Build not automatically started.'
