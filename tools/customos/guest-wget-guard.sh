#!/bin/bash
# Temporary build-tool guard; install only in the disposable guest rootfs.
# Remove before repacking. This file must never ship in the baseline ISO.
set -uo pipefail

readonly guarded_url='https://github.com/vinceliuice/Tela-circle-icon-theme/archive/refs/heads/master.zip'
readonly expected_installer_sha256='9ccdd4c0b7141574dc894d6f7f060ddb9d446b2e8ba068e31ef108e9b8fba49c'
readonly expected_archive_sha256='9734020f5eb46d5f7f8c1f10165189ce1c49f583f19dc0444e3a1e69f7947c37'
readonly audit_file='/tmp/customos-download-audit.txt'
readonly rejection_file='/tmp/customos-download-rejected'
readonly durable_audit_file='/var/log/customos-build-download-audit.txt'
readonly durable_rejection_file='/var/log/customos-download-rejected'
guarded=0
output=''
expect_output=0

for arg in "$@"; do
    if [ "$expect_output" -eq 1 ]; then
        output="$arg"
        expect_output=0
        continue
    fi
    case "$arg" in
        "$guarded_url") guarded=1 ;;
        -O|--output-document) expect_output=1 ;;
        --output-document=*) output="${arg#--output-document=}" ;;
        -O?*) output="${arg#-O}" ;;
    esac
done

append_audit() {
    printf '%s\n' "$1" >> "$audit_file" && printf '%s\n' "$1" >> "$durable_audit_file"
}

reject() {
    append_audit "REJECTED Tela download: $1" || printf 'Cannot write download audit\n' >&2
    printf '%s\n' "$1" >> "$rejection_file" || printf 'Cannot write temporary rejection marker\n' >&2
    printf '%s\n' "$1" >> "$durable_rejection_file" || printf 'Cannot write durable rejection marker\n' >&2
    # Only the output used by the inspected CaramOS hook may be removed.
    if [ "$output" = /tmp/tela-icons.zip ]; then
        rm -f -- /tmp/tela-icons.zip
    fi
    printf 'CustomOS build guard rejected Tela download: %s\n' "$1" >&2
    exit 1
}

if [ "$guarded" -eq 1 ]; then
    [ "$output" = /tmp/tela-icons.zip ] || reject 'unexpected output path'
    append_audit "BEGIN reviewed Tela URL; output=$output" || reject 'cannot write audit files'
fi

/usr/bin/wget "$@"
download_status=$?
if [ "$guarded" -eq 0 ]; then
    exit "$download_status"
fi
[ "$download_status" -eq 0 ] || reject "wget exit $download_status"

archive_hash=$(sha256sum -- "$output") || reject 'cannot hash downloaded archive'
archive_hash="${archive_hash%% *}"
append_audit "archive_sha256=$archive_hash" || reject 'cannot write archive audit'
[ "$archive_hash" = "$expected_archive_sha256" ] || reject 'archive SHA256 differs from reviewed ZIP'
installer_hash=$(unzip -p "$output" 'Tela-circle-icon-theme-master/install.sh' | sha256sum) \
    || reject 'cannot read installer from archive'
installer_hash="${installer_hash%% *}"
append_audit "installer_sha256=$installer_hash" || reject 'cannot write installer audit'
[ "$installer_hash" = "$expected_installer_sha256" ] || reject 'installer SHA256 differs from reviewed LF bytes'
append_audit "VERIFIED Tela install.sh $installer_hash archive $archive_hash" || reject 'cannot write verification marker'
exit 0
