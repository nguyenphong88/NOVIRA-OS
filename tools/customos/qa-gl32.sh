#!/bin/bash
# Dev13 only. No changes to the ISO or dev11 backing image.
set -euo pipefail
export LC_ALL=C
[[ $EUID == 0 && $(hostname) == customos-qa && $(cat /run/novira-gl32) == dev13 ]]
[[ $(ls /sys/class/net) == lo && $(findmnt -no SOURCE /) == /dev/vda2 ]]
[[ $(lsblk -no LABEL /dev/sr0) == NOVIRA_GL32 && $(findmnt -no SOURCE /mnt) == /dev/sr0 ]]
cd /mnt
exec 9>/run/novira-gl32.lock
flock -n 9
files=(/mnt/*.deb)
[[ ${#files[@]} == 40 && -z $(dpkg --audit) ]]
sha256sum -c --strict SHA256SUMS >/run/gl32.check
[[ $(grep -c ': OK$' /run/gl32.check) == 40 ]]
args=(--no-install-recommends --no-remove -o Dir::Etc::sourceparts=- -o Dir::Etc::sourcelist=/dev/null install "${files[@]}")
apt-get -s "${args[@]}" >/run/gl32.plan
grep 'upgraded,' /run/gl32.plan
sha256sum /run/gl32.plan
[[ $(grep -c '^Inst ' /run/gl32.plan) == 40 ]]
[[ $(grep -c '^Inst .*local-deb' /run/gl32.plan) == 40 ]]
case ${1:-} in
    plan) echo PLAN_OK ;;
    apply)
        [[ ${2:-} =~ ^[0-9a-f]{64}$ ]]
        echo "$2  /run/gl32.plan" | sha256sum -c -
        DEBIAN_FRONTEND=noninteractive apt-get -y -o Dpkg::Options::=--force-confold "${args[@]}"
        audit=$(dpkg --audit)
        [[ -z $audit ]]
        dpkg-query -W wine32:i386 libgl1:i386 libgl1-mesa-dri:i386
        echo GL32_OK ;;
    *) exit 2 ;;
esac
