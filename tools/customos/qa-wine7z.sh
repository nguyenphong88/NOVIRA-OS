#!/bin/bash
# Disposable offline NOVIRA guest only. No downloads, no prefix deletion.
set -euo pipefail
[[ $EUID != 0 && $(hostname) == customos-qa && -f /run/novira-wine-lab ]]
[[ $(cat /run/novira-wine-lab) == dev10 && $(stat -c %u /run/novira-wine-lab) == 0 ]]
[[ -n ${DISPLAY:-} && -x /usr/lib/wine/wine64 ]]
export WINEARCH=win64 WINEDEBUG=-all WINEDLLOVERRIDES='mscoree,mshtml,winemenubuilder.exe=d'
wine=/usr/lib/wine/wine64
case ${1:-} in
    exe) pin=9b697f65ecc2d9b0152f5ee96d72dde522a7827690349d9307935dacf40f42ec ;;
    msi) pin=6dc822569e777d9a3ecd5ffcbc22b55600af87e6c5d9810a64e8566cf5a4af9f ;;
    *) exit 2 ;;
esac
installer="/mnt/7z2606-x64.$1"
echo "$pin  $installer" | sha256sum -c -
export WINEPREFIX="$HOME/novira-qa-7z-$1"
app="$WINEPREFIX/drive_c/Program Files/7-Zip"
run() { timeout -k 20s 1200s "$wine" "$@"; }
case ${2:-} in
    install)
        mkdir -m700 "$WINEPREFIX"
        run wineboot.exe -i
        echo INITIALIZED
        cp "$installer" "$WINEPREFIX/drive_c/setup.$1"
        if [[ $1 == exe ]]; then
            run 'C:\setup.exe' /S
        else
            run msiexec.exe /i 'C:\setup.msi' /qn /norestart /L*v 'C:\install.log'
        fi
        test -f "$app/7z.exe"
        echo INSTALLED ;;
    check)
        test -f "$app/7z.exe"
        cd "$WINEPREFIX/drive_c"
        mkdir qa-data
        cd qa-data
        printf '%s\n' 'NOVIRA thử nén tiếng Việt 0123456789' > 'Tài liệu.txt'
        run "$app/7z.exe" a sample.7z 'Tài liệu.txt'
        run "$app/7z.exe" t sample.7z
        run "$app/7z.exe" x sample.7z -orestored
        cmp 'Tài liệu.txt' 'restored/Tài liệu.txt'
        du -sh "$WINEPREFIX"
        echo ROUNDTRIP_OK ;;
    gui) run "$app/7zFM.exe" ;;
    uninstall)
        test -f "$app/7z.exe"
        if [[ $1 == msi ]]; then
            run msiexec.exe /x 'C:\setup.msi' /qn /norestart
        else
            run "$app/Uninstall.exe" /S
        fi
        for i in {1..30}; do [[ -e "$app/7z.exe" ]] || break; sleep 2; done
        test ! -e "$app/7z.exe" && test ! -e "$app/7zFM.exe" || exit 1
        cd "$WINEPREFIX/drive_c/qa-data"
        cmp 'Tài liệu.txt' 'restored/Tài liệu.txt'
        echo UNINSTALLED_DATA_PRESENT ;;
    *) exit 2 ;;
esac
