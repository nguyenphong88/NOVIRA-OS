# SPDX-License-Identifier: GPL-3.0-or-later
"""Candidate for Live restart, after live_poweroff.py. Never change an installed system."""
import argparse
from pathlib import Path
import stat
import tempfile
import live_poweroff as live

MSG = b'    MSG_FALLBACK="Please remove the installation medium, then reboot."\n'
EJECT = b'    eject -p -m $device >/dev/null 2>&1\n'
STTY = b'            stty sane < /dev/console\n'
USB = b'''
    # NOVIRA: on a removable USB stick the loop device may still back /rofs.
    # Defer manual removal until firmware starts, without issuing SCSI eject.
    novira_usb=
    case "$device" in
        /dev/sd[a-z])
            case "$(readlink -f "/sys/class/block/${device##*/}/device")" in
                */usb[0-9]*/*)
                    novira_usb=1
                    MSG="Press ENTER to restart. Remove the USB drive when the computer logo appears."
                    MSG_FALLBACK="$MSG"
                    ;;
            esac
            ;;
    esac
'''
CONSOLE = b'''            if [ "$novira_usb" ]; then
                stty icanon echo < /dev/console
            else
                stty sane < /dev/console
            fi
'''
SKIP = b'    if [ -z "$novira_usb" ]; then\n    ' + EJECT + b'    fi\n'


def transform(data):
    prior = data.replace(MSG + USB, MSG).replace(CONSOLE, STTY).replace(SKIP, EJECT)
    if live.patch(prior) != prior or any(prior.count(k) != 1 for k in (MSG, EJECT, STTY)):
        raise ValueError('Review Casper restart source')
    out = prior.replace(MSG, MSG + USB).replace(STTY, CONSOLE).replace(EJECT, SKIP)
    if data not in (prior, out):
        raise ValueError('Partial restart patch')
    return out


def stage(root, action):
    path = root / live.STOP
    if (not root.is_absolute() or root == Path(root.anchor) or path.resolve(strict=True) != path
            or not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError('Expected offline Casper file')
    data = path.read_bytes()
    result = transform(data)
    if data == result:
        return
    marker = root.parent / 'INTEGRATED'
    if (action != 'apply' or root.parts[-3:] != ('build', 'customos', 'squashfs')
            or marker.is_symlink() or not marker.is_file()):
        raise ValueError('Check restart patch and integrated stage')
    with tempfile.TemporaryDirectory(dir=path.parent) as d:
        new = Path(d) / 'casper-stop'
        new.write_bytes(result)
        new.chmod(stat.S_IMODE(path.stat().st_mode))
        new.replace(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['apply', 'verify'])
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    stage(args.root, args.action)
