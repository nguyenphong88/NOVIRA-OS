#!/bin/sh
# Casper ejects the medium before PID 1 execs systemd-shutdown. Resolve the
# actual amd64 ELF closure while the Live filesystem can still serve faults.
set -eu
export LC_ALL=C PATH=/usr/sbin:/usr/bin:/sbin:/bin
unset LD_PRELOAD LD_LIBRARY_PATH LD_AUDIT
case "${1:-}" in
    --list) ;;
    '') [ -f /run/.casper-boot ] || exit 0 ;;
    *) exit 2 ;;
esac
loader=/lib64/ld-linux-x86-64.so.2
paths() {
    printf '%s\n' "$loader" /etc/ld.so.cache /usr/lib/systemd/system-shutdown/*
    for elf in /usr/lib/systemd/systemd-shutdown /usr/lib/systemd/systemd \
        /usr/bin/systemctl /usr/bin/dash /usr/sbin/mdadm /usr/bin/plymouth \
        /usr/sbin/plymouthd /usr/lib/x86_64-linux-gnu/plymouth/script.so; do
        [ -f "$elf" ] || continue
        printf '%s\n' "$elf"
        "$loader" --list "$elf" | awk '$2 == "=>" && $3 ~ /^\// {print $3}'
    done
}
# Do not source hook scripts or execute them. cat follows SONAME links and
# actually reads each file, unlike opening it for append on the overlay.
paths | sort -u | while IFS= read -r path; do
    [ -f "$path" ] || continue
    if [ "${1:-}" = --list ]; then
        printf '%s\n' "$path"
    else
        cat -- "$path" >/dev/null || :
    fi
done
