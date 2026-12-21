#!/bin/bash
# Run from the checkout, after branding, live_poweroff.py and the last APT/cache step.
set -euo pipefail
[[ $# == 2 && ( $1 == apply || $1 == verify ) ]]
mode=$1
r=$2
[[ $r == /* && $r != / && $(realpath -e "$r") == "$r" ]]
if [[ $mode == apply ]]; then
    [[ $EUID == 0 && $(hostname) == customos-builder && $(cat /sys/block/vda/serial) == NVR29BUILD ]]
    [[ $(findmnt -no FSTYPE -M "$r") == overlay ]]
    for ns in mnt net;do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]];done
fi
for tool in desktop/stage_settings desktop/stage_spices installer/stage_usb_restart apt-isolation/retire;do
    python3 -B "custom/$tool.py" "$mode" "$r"
done
python3 -B custom/apt-isolation/check.py "$r"
sh -n "$r/usr/sbin/casper-stop"
