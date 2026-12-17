#!/bin/bash
# Disposable dev27 ONLY. Start in a private mount and network namespace.
# sudo unshare --mount --net --propagation private bash guest-dev27-efi.sh
set -euo pipefail
[[ $EUID == 0 && $(readlink /proc/self/ns/mnt) != "$(readlink /proc/1/ns/mnt)" ]]
[[ $(readlink /proc/self/ns/net) != "$(readlink /proc/1/ns/net)" ]]
[[ $(hostname) == customos-builder && $(findmnt -no PROPAGATION /) == private && -d /sys/firmware/efi ]]
[[ $(cat /sys/block/vda/serial) == NVR27BUILD && $(cat /sys/block/vdb/serial) == NVR27TEST && $(cat /sys/block/vdb/size) == 134217728 ]]
[[ $(lsblk -nro LABEL /dev/vdb2) == NOVIRA && $(blkid -o value -s LABEL /dev/sr1) == "NOVIRA 0.1 Preview" ]]
base=/home/builder/dev27
cd "$base"
mkdir -p live iso installed
for d in live iso installed; do
    [[ $(realpath -e "$d") == "$base/$d" ]]
done
mount -o ro /dev/sr1 iso
mount -o loop,ro iso/casper/filesystem.squashfs live
[[ $(blkid -s PARTUUID -o value /dev/vdb1) == 948d4328-1df3-4314-8f3e-3903627b5e94 ]]
[[ $(blkid -s UUID -o value /dev/vdb2) == a9039e46-c80f-425b-bc65-a008349e4fb0 ]]
if findmnt -nr -S /dev/vdb1 || findmnt -nr -S /dev/vdb2; then exit 1; fi
scratch=$(mktemp -d "$base/stage.XXXXXXXX")
mkdir "$scratch"/{upper,work,view}
mount -t overlay overlay -o "lowerdir=$base/live,upperdir=$scratch/upper,workdir=$scratch/work" "$scratch/view"
python3 stage_efi.py --live "$scratch/view"
python3 stage_efi.py --live --check "$scratch/view"
python3 stage_mint_ui.py "$scratch/view"
mkdir "$scratch/media"
cp -a iso/{boot,isolinux} "$scratch/media/"
chmod -R u+w "$scratch/media"
python3 apply_boot.py --novira-live --iso-tree "$scratch/media" \
    --assets "$scratch/view/usr/share/customos/branding/runtime" --backup "$scratch/prev"
for f in boot/grub/grub.cfg isolinux/live.cfg; do
    [[ $(grep -c 'username=novira hostname=novira' "$scratch/media/$f") == 3 ]]
    diff -u "iso/$f" <(sed 's/username=novira hostname=novira/username=caram hostname=caram/' "$scratch/media/$f")
done
grub-script-check "$scratch/media/boot/grub/grub.cfg"
mount /dev/vdb2 installed
[[ $(realpath -e installed/boot/efi) == "$base/installed/boot/efi" ]]
mount /dev/vdb1 installed/boot/efi
esp=installed/boot/efi
python3 stage_efi.py installed
python3 stage_efi.py --check installed
python3 stage_mint_ui.py installed
python3 stage_mint_ui.py installed
for file in etc/default/grub etc/default/grub.d/{50_linuxmint.cfg,90-customos-branding.cfg} etc/issue.net usr/local/bin/neofetch; do
    cmp "$scratch/view/$file" "installed/$file"
done
cat installed/etc/issue.net
for d in dev proc sys; do
    mount --rbind /$d installed/$d
    mount --make-rslave installed/$d
done
mount -t tmpfs tmpfs installed/run
chroot installed /bin/sh -n /usr/local/bin/neofetch
chroot --userspec=65534:65534 installed /usr/bin/env HOME=/tmp TERM=dumb /usr/local/bin/neofetch --stdout > "$scratch/info"
grep -i 'NOVIRA' "$scratch/info"
if grep -qi 'caramos' "$scratch/info"; then exit 1; fi
# Keep old loader bytes for comparison but exclude from OVMF fallback discovery.
if [[ -d $esp/EFI/caramos && ! -e $esp/dev27-original ]]; then
    mv -T -- "$esp/EFI/caramos" "$esp/dev27-original"
fi
[[ -f $esp/dev27-original/shimx64.efi && ! -e $esp/EFI/caramos ]]
# Ubiquity used this command on dev25, with vda instead of the clone vdb.
chroot installed grub-install --force --target x86_64-efi /dev/vdb
sync
efibootmgr -v > "$scratch/firmware"
grep -E '^BootOrder|NOVIRA|CaramOS' "$scratch/firmware" | cut -c1-165
first=$(sed -nE 's/^BootOrder: ([[:xdigit:]]{4}).*/\1/p' "$scratch/firmware")
[[ -n $first && $(grep -cE '^Boot....\*? NOVIRA[[:space:]]' "$scratch/firmware") == 1 ]]
grep "^Boot$first\* NOVIRA" "$scratch/firmware" | grep -Fiq 'File(\EFI\novira\shimx64.efi)'
ls "$esp/EFI"
[[ ! -e $esp/EFI/caramos ]]
for file in shimx64.efi grubx64.efi mmx64.efi grub.cfg; do
    cmp "$esp/dev27-original/$file" "$esp/EFI/novira/$file"
done
iconv -f UTF-16LE "$esp/EFI/novira/BOOTX64.CSV" | tr -d '\000\r' | grep -Fx 'shimx64.efi,NOVIRA,,This is the boot entry for NOVIRA'
# Keep the builder disk out of the test menu. Override exists only in this namespace.
mkdir "$scratch/defaults"
cp -a installed/etc/default/grub.d/. "$scratch/defaults/"
echo GRUB_DISABLE_OS_PROBER=true > "$scratch/defaults/99-dev27.cfg"
mount --bind "$scratch/defaults" installed/etc/default/grub.d
chroot installed update-grub
grep '^menuentry ' installed/boot/grub/grub.cfg | cut -c1-90
if grep -i 'caramos' installed/boot/grub/grub.cfg; then exit 1; fi
sync
echo dev27-efi-stage-complete
