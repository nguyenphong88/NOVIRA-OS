#!/bin/bash
# Disposable Live-VM test: never use the logged-in user's configuration directory.
set -euo pipefail
grep -qw boot=casper /proc/cmdline
[[ $(findmnt -n -o FSTYPE /) == overlay ]]
script=/tmp/customos-qa/caramos-theme-apply
[[ -f $script ]]
base=$(mktemp -d /tmp/customos-firstlogin.XXXXXXXX)
[[ $base == /tmp/customos-firstlogin.* ]]
trap 'rm -rf -- "$base"' EXIT
export HOME=$base XDG_CONFIG_HOME=$base/config XDG_CACHE_HOME=$base/cache
export CUSTOMOS_FIRSTLOGIN_SCRIPT=$script
dbus-run-session -- bash -euo pipefail <<'CHECK'
expected="'file:///usr/share/customos/branding/wallpaper.svg'"
for schema in org.cinnamon.desktop.background org.gnome.desktop.background; do
 [[ $(gsettings get "$schema" picture-uri) == "$expected" ]]
done
bash "$CUSTOMOS_FIRSTLOGIN_SCRIPT"
for schema in org.cinnamon.desktop.background org.gnome.desktop.background; do
 [[ $(gsettings get "$schema" picture-uri) == "$expected" ]]
 gsettings set "$schema" picture-uri 'file:///tmp/customos-qa-personal.png'
done
[[ -f $HOME/.config/caramos-theme-applied ]]
rm -- "$HOME/.config/caramos-theme-applied"
bash "$CUSTOMOS_FIRSTLOGIN_SCRIPT"
for schema in org.cinnamon.desktop.background org.gnome.desktop.background; do
 [[ $(gsettings get "$schema" picture-uri) == "'file:///tmp/customos-qa-personal.png'" ]]
done
echo FIRSTLOGIN_DEFAULT_AND_PERSONAL_PREFERENCE_PASS
CHECK
