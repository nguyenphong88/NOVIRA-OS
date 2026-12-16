#!/bin/bash
# Isolated builder only. Runtime must already be present from the approved APT transaction.
set -euo pipefail
root=/home/builder/src/CustomOS/build/customos/squashfs
deb=/home/builder/customos-packages/novira-windows-bridge.deb
[[ $EUID == 0 && $(realpath -e "$root") == "$root" && -f $root/../INTEGRATED ]]
[[ $(realpath -e "$root/tmp") == "$root/tmp" && $(realpath -e "$deb") == "$deb" ]]
stage=$(mktemp -d "$root/tmp/novira-bridge.XXXXXXXX")
trap 'rm -f -- "$stage/bridge.deb"; rmdir -- "$stage"' EXIT
install -m644 "$deb" "$stage/bridge.deb"
echo "dca11f4e251ec6550035f92600a4cba524aead3dbd401f341d074f2dd4de92cf  $stage/bridge.deb" | sha256sum -c -
chroot "$root" /usr/bin/env LC_ALL=C DEBIAN_FRONTEND=noninteractive /bin/bash -eu -c '
    for p in wine wine64 wine32:i386 bubblewrap libseccomp2 python3 python3-gi gir1.2-gtk-3.0 xdg-utils;do
        dpkg-query -W -f="\${Status}\\n" "$p" | grep -Fx "install ok installed" || exit 1
    done
    dpkg --no-act -i "$1"
    dpkg -i "$1"
    audit=$(dpkg --audit)
    [[ -z $audit ]]
    test -x /usr/bin/novira-windows-bridge
    test -x /usr/bin/novira-bridge-associations
    update-desktop-database /usr/share/applications
' bash "${stage#"$root"}/bridge.deb"
