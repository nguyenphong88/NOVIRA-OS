#!/bin/bash
# Only for the second, disposable dev31 installation. Do not include on R3.
set -euo pipefail
umask 022
[[ $EUID == 0 && $(cat /sys/class/dmi/id/sys_vendor) == QEMU ]]
[[ $(cat /sys/block/vda/serial) == NVR31INSTALL && $(findmnt -nro SOURCE /) == /dev/vda3 ]]
[[ $(ls /sys/class/net) == lo && ! -e /sys/firmware/efi ]]
[[ $(dpkg-query -W -f='${Version}' novira-windows-bridge) == '0.1~lab12.16' ]]
[[ ! -e /home/qa/.local/share/novira/bridge ]]
for arch in i386 amd64; do
    [[ $(dpkg-query -W -f='${Status} ${Version}' mesa-vulkan-drivers:$arch) == 'install ok installed 25.2.8-0ubuntu0.24.04.5' ]]
done
cd /media/qa/NV31LAB
[[ $(pwd -P) == /media/qa/NV31LAB ]]
[[ $(findmnt -nro SOURCE,FSTYPE .) == '/dev/sr0 iso9660' && ,$(findmnt -nro OPTIONS .), == *,ro,* ]]
sha256sum -c --strict - <<'SUMS'
200d1da8da1020024a6973523cb59d0b4f61bf53975f971a9f534badd1b9f87e  novira-windows-bridge_0.1~lab12.18_amd64.deb
a10f5a44f8bc5470310dad60b78f785d6320c25e17911efde52b5712ee1a9259  wine-devel_11.7~noble-1_amd64.deb
a0c11ff581efeb832ce23f00fc134cf805cf492adfebda1c500e1b24221301c4  wine-devel-amd64_11.7~noble-1_amd64.deb
3a42b05e32ec41a1674911a07c63c40eb7dbf1c46f173a800d46e22be0870b56  wine-devel-i386_11.7~noble-1_i386.deb
dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8  ZaloSetup-26.11.12.exe
SUMS
[[ $(realpath /opt) == /opt && ! -e /opt/novira && ! -L /opt/novira ]]
mkdir /opt/novira
for file in wine-devel_11.7~noble-1_amd64.deb wine-devel-amd64_11.7~noble-1_amd64.deb wine-devel-i386_11.7~noble-1_i386.deb; do
    dpkg-deb -x "$file" /opt/novira/wine-11.7
done
dpkg -i novira-windows-bridge_0.1~lab12.18_amd64.deb
echo 'QA only. Run the installer as the unprivileged desktop user.'
