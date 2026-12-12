#!/bin/bash
# Only on the disposable, offline dev11 guest with the reviewed CD.
set -euo pipefail
export LC_ALL=C
[[ $EUID == 0 && $(hostname) == customos-qa && $(cat /run/novira-wine-lab) == dev11 ]]
[[ $(ls /sys/class/net) == lo && $(findmnt -no SOURCE /) == /dev/vda2 ]]
[[ $(lsblk -no LABEL /dev/sr0) == NOVIRA_BRIDGE ]]
cd /mnt
[[ $(findmnt -no SOURCE .) == /dev/sr0 ]]
args=(--no-install-recommends --no-remove install /mnt/*.deb)
[[ ${#args[@]} == 252 ]]
case ${1:-} in
    plan)
        sha256sum -c --strict SHA256SUMS > /run/novira-lab-check
        [[ $(grep -c ': OK$' /run/novira-lab-check) == 249 ]]
        dpkg --add-architecture i386
        apt-get -s "${args[@]}" > /run/novira-lab-plan
        grep -E 'upgraded,|^Inst (wine|novira-windows|libc6 |systemd )' /run/novira-lab-plan
        sha256sum /run/novira-lab-plan ;;
    apply)
        [[ ${2:-} =~ ^[0-9a-f]{64}$ ]]
        apt-get -s "${args[@]}" >/run/novira-lab-repeat
        echo "$2  /run/novira-lab-repeat" | sha256sum -c -
        DEBIAN_FRONTEND=noninteractive apt-get -y -o Dpkg::Options::=--force-confold "${args[@]}"
        dpkg --audit
        dpkg-query -W wine32:i386 wine64 novira-windows-bridge ;;
    *) exit 2 ;;
esac
