#!/bin/bash
# Development ISO only; release acceptance is intentionally a separate QA gate.
set -eo pipefail
if [[ ${1:-} == --help ]]; then
    echo 'sudo bash guest-custom-repack.sh [CustomOS-REV-cinnamon-amd64.iso] (project builder only)'
    exit 0
fi
[[ $EUID == 0 ]]
SCRIPT_DIR=/home/builder/src/CustomOS
cd "$SCRIPT_DIR"
export GITHUB_ACTIONS=false
source scripts/config.sh
source scripts/utils.sh
source scripts/repack.sh
WORK_DIR=$SCRIPT_DIR/build/customos
[[ $(realpath -e "$WORK_DIR") == /home/builder/src/CustomOS/build/customos ]]
[[ -f $WORK_DIR/INTEGRATED ]]
if grep -F " $WORK_DIR/squashfs/" /proc/self/mountinfo; then
    echo 'Active rootfs mounts: refusing repack' >&2
    exit 1
fi
OUTPUT_ISO=${1:-CustomOS-0.1-dev-cinnamon-amd64.iso}
[[ $OUTPUT_ISO =~ ^(CustomOS|NOVIRA)-[A-Za-z0-9._-]+\.iso$ ]] || { echo 'Invalid project output basename' >&2; exit 1; }
[[ ! -e $OUTPUT_ISO ]] || { echo 'Existing ISO preserved; choose a reviewed new output version' >&2; exit 1; }
ISO_VOLUME_LABEL=$(python3 -c 'import json,unicodedata; b=json.load(open("custom/branding/brand.json")); s=b["product_name"]+" "+b["display_version"]; print(unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode()[:32])')
[[ -n $ISO_VOLUME_LABEL ]]
SQUASHFS_COMP=lz4
SQUASHFS_OPTS='-noappend -processors 2 -mem 1G'
variant=standard
preview_dir=/home/builder/p10-check
input_options=()
if [[ $OUTPUT_ISO == NOVIRA-0.1-preview9-cinnamon-amd64.iso ]]; then
    variant=preview9
elif [[ $OUTPUT_ISO =~ ^NOVIRA-0\.1-preview10-(r2|r3|r3b|r4|r5)-cinnamon-amd64\.iso$ ]]; then
    revision=${BASH_REMATCH[1]}
    variant=preview10
    [[ $(cat /sys/block/vda/serial) == NVR29BUILD && $(findmnt -no FSTYPE -M "$WORK_DIR/squashfs") == overlay ]]
    if [[ $revision != r2 ]]; then
        preview_dir=/home/builder/p10-$revision-check
        input_options=(--wordcraft-preview)
    fi
fi
if [[ $OUTPUT_ISO == NOVIRA-0.1-preview8-bridge-cinnamon-amd64.iso ]]; then
    variant=bridge
    bash custom/windows-bridge/stage.sh
fi
if [[ $OUTPUT_ISO == NOVIRA-* ]]; then
    python3 custom/localization/stage.py --rootfs "$WORK_DIR/squashfs" "${input_options[@]}"
    python3 custom/branding/stage_labels.py "$WORK_DIR/squashfs"
    python3 custom/branding/stage_report.py "$WORK_DIR/squashfs"
    chroot "$WORK_DIR/squashfs" /usr/bin/gtk-update-icon-cache -f -t /usr/share/icons/hicolor
    python3 custom/installer/novira_labels.py "$WORK_DIR/squashfs"
    python3 custom/installer/live_poweroff.py "$WORK_DIR/squashfs"
    python3 custom/transfer/stage.py --rootfs "$WORK_DIR/squashfs"
    python3 custom/lab-removal/stage.py --rootfs "$WORK_DIR/squashfs"
    python3 custom/drivers/stage.py --rootfs "$WORK_DIR/squashfs"
    python3 custom/app-center/sync_skel.py --rootfs "$WORK_DIR/squashfs"
    python3 custom/app-center/stage_fonts.py "$WORK_DIR/squashfs"
    chroot "$WORK_DIR/squashfs" /usr/bin/update-desktop-database /usr/share/applications
    python3 custom/branding/stage_session.py "$WORK_DIR/squashfs"
    python3 custom/update-isolation/stage_session_helpers.py "$WORK_DIR/squashfs"
    python3 custom/branding/stage_efi.py --live "$WORK_DIR/squashfs"
    python3 custom/branding/stage_mint_ui.py "$WORK_DIR/squashfs"
    python3 custom/branding/greeter.py "$WORK_DIR/squashfs"
    python3 custom/localization/english_entries.py "$WORK_DIR/squashfs"
    python3 custom/desktop/sync_nemo.py --rootfs "$WORK_DIR/squashfs"
    python3 custom/desktop/notifications.py --rootfs "$WORK_DIR/squashfs"
    python3 custom/desktop/stage_search.py "$WORK_DIR/squashfs"
    if [[ $variant == preview10 && $revision != r2 ]]; then
        python3 custom/desktop/stage_panel_scale.py "$WORK_DIR/squashfs"
    fi
    if [[ $variant == preview9 || $variant == preview10 ]]; then
        python3 custom/windows-bridge/preview9.py "$WORK_DIR/squashfs"
    fi
    python3 custom/branding/apply_boot.py --novira-live --hide-oem --iso-tree "$WORK_DIR/custom" \
        --assets "$WORK_DIR/squashfs/usr/share/customos/branding/runtime" \
        --backup "${NOVIRA_BACKUP_DIR:-$WORK_DIR/boot-before-$OUTPUT_ISO}"
    python3 custom/branding/check_media.py --hide-oem "$WORK_DIR/custom" "$WORK_DIR/squashfs"
fi
python3 custom/build-metadata/manifest.py --rootfs "$WORK_DIR/squashfs" --casper "$WORK_DIR/custom/casper"
manifest_variant=$variant
if [[ $variant == preview10 && $revision != r2 ]]; then manifest_variant=preview10$revision; fi
python3 custom/windows-bridge/check_iso.py "$WORK_DIR/custom/casper" "$manifest_variant"
if [[ $variant == preview9 || $variant == preview10 ]]; then
    # The inherited repacker's tmp/* glob leaves a hidden dconf cache behind.
    # Only clear the temporary content on this private, disposable stage.
    stage=$WORK_DIR/squashfs
    [[ $(findmnt -n -o FSTYPE -M "$stage") == overlay ]]
    for dir in "$stage/tmp" "$stage/var/tmp"; do
        [[ $(realpath -e "$dir") == "$dir" && -d $dir ]]
        find "$dir" -xdev -mindepth 1 -delete
        [[ -z $(find "$dir" -mindepth 1 -print -quit) ]]
    done
    chmod 0644 "$stage/usr/share/applications/novira-windows-transfer.desktop"
fi
if [[ $variant == preview10 ]]; then
    python3 custom/build-metadata/image_state.py "$stage"
fi
# The next development build must not silently skip isolation if the package is missing.
if [[ ${revision:-} == r5 ]]; then
    test -x "$WORK_DIR/squashfs/usr/bin/novira-update-check"
fi
# Only images with the new policy package. Historical preview recipes stay pinned.
if [[ $OUTPUT_ISO == NOVIRA-* && -f $WORK_DIR/squashfs/usr/bin/novira-update-check ]]; then
    stage=$WORK_DIR/squashfs
    [[ $(cat /sys/block/vda/serial) == NVR29BUILD && $(findmnt -no FSTYPE -M "$stage") == overlay ]]
    python3 -B custom/apt-isolation/stage.py apply "$stage"
    python3 -B custom/apt-isolation/stage.py verify "$stage"
    python3 -B custom/apt-isolation/check.py "$stage"
    if [[ ${revision:-} == r5 ]]; then
        python3 -B custom/apt-isolation/cache.py apply "$stage"
        python3 -B custom/apt-isolation/cache.py verify "$stage"
    fi
fi
if [[ $variant == preview10 && ${2:-} == smoke ]]; then
    cd "$preview_dir"
    bash guest-p9-smoke.sh "$stage"
    exit
fi
step_repack
sha256sum "$OUTPUT_ISO" > "$OUTPUT_ISO.sha256"
xorriso -indev "$OUTPUT_ISO" -report_el_torito plain > "$WORK_DIR/boot-records.txt" 2>&1
printf '%s\n' 'DEVELOPMENT_ISO_BUILD_COMPLETE (not release accepted)'
