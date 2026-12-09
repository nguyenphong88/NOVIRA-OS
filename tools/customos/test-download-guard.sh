#!/bin/bash
# Integration test on the disposable builder VM, outside the CaramOS checkout.
set -euo pipefail
test "$(hostname)" = customos-builder
readonly guard="${1:?Pass the reviewed guard path}"
readonly evidence="$HOME/evidence/download-guard-tests"
readonly scratch="$HOME/guard-tests"
readonly url='https://github.com/vinceliuice/Tela-circle-icon-theme/archive/refs/heads/master.zip'
readonly durable_audit='/var/log/customos-build-download-audit.txt'
readonly durable_reject='/var/log/customos-download-rejected'
mkdir -p "$evidence" "$scratch"
for path in /tmp/tela-icons.zip /tmp/customos-download-audit.txt /tmp/customos-download-rejected "$durable_audit" "$durable_reject"; do
    if sudo -n test -e "$path"; then
        echo "Refusing to overwrite existing guard test path: $path" >&2
        exit 1
    fi
done
cleanup() {
    sudo -n rm -f -- /tmp/tela-icons.zip /tmp/customos-download-audit.txt \
        /tmp/customos-download-rejected "$durable_audit" "$durable_reject"
}
trap cleanup EXIT
exec > >(tee "$evidence/test.log") 2>&1
date --iso-8601=seconds
sha256sum "$guard" > "$evidence/guard.sha256"
bash -n "$guard"

echo 'CASE exact official archive: expect acceptance'
sudo -n /bin/bash "$guard" -q -O /tmp/tela-icons.zip "$url"
sudo -n test -s /tmp/tela-icons.zip
sudo -n test ! -e "$durable_reject"
sudo -n grep -q '^VERIFIED Tela install.sh 9ccdd4c0b7141574dc894d6f7f060ddb9d446b2e8ba068e31ef108e9b8fba49c archive 9734020f5eb46d5f7f8c1f10165189ce1c49f583f19dc0444e3a1e69f7947c37$' "$durable_audit"
sudo -n cat "$durable_audit" > "$evidence/accepted-audit.txt"
sudo -n sha256sum /tmp/tela-icons.zip > "$evidence/accepted-archive.sha256"
echo 'PASS exact archive accepted with verified hashes and durable audit'
cleanup

echo 'CASE wrong expected archive hash: expect rejection before installer execution'
sed "s/^readonly expected_archive_sha256=.*/readonly expected_archive_sha256='0000000000000000000000000000000000000000000000000000000000000000'/" \
    "$guard" > "$scratch/guard-wrong-hash.sh"
bash -n "$scratch/guard-wrong-hash.sh"
set +e
sudo -n /bin/bash "$scratch/guard-wrong-hash.sh" -q -O /tmp/tela-icons.zip "$url"
rejection_status=$?
set -e
test "$rejection_status" -eq 1
sudo -n test ! -e /tmp/tela-icons.zip
sudo -n test -s "$durable_reject"
sudo -n grep -qx 'archive SHA256 differs from reviewed ZIP' "$durable_reject"
sudo -n cat "$durable_audit" > "$evidence/rejected-audit.txt"
sudo -n cat "$durable_reject" > "$evidence/rejected-marker.txt"
printf 'rejected_exit=%s\n' "$rejection_status" > "$evidence/rejected-result.txt"
if sudo -n grep -q '^VERIFIED' "$durable_audit"; then
    echo 'FAIL rejected archive received a VERIFIED marker' >&2
    exit 1
fi
echo 'PASS mismatched expected hash rejected, archive removed, durable rejection retained'
cleanup
trap - EXIT
printf 'PASS\n' > "$evidence/result.txt"
echo 'PASS all guard integration tests; temporary guest marker/archive paths removed'
