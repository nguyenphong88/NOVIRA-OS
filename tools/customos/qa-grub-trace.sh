#!/bin/bash
# Diagnose generated titles on the named disposable installed QA guest.
set -euo pipefail
[[ $EUID == 0 ]]
[[ $(findmnt -n -o SOURCE /) == /dev/vda2 ]]
! grep -qw boot=casper /proc/cmdline
work=/tmp/customos-qa
mkdir -p "$work"
[[ ! -e $work/grub-proposed.cfg ]]
sh -x /usr/sbin/grub-mkconfig -o "$work/grub-proposed.cfg" > "$work/grub-trace.stdout" 2> "$work/grub-trace.log"
echo GRUB_TRACE_COMPLETE
grep -n '^menuentry ' "$work/grub-proposed.cfg"
grep -nE 'GRUB_DISTRIBUTOR=|GRUB_TITLE=|OS=|os=|CaramOS' "$work/grub-trace.log" | tail -n 35
