# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply to a fresh disposable overlay AFTER stage_labels and stage_report."""
import argparse
from hashlib import sha256
from pathlib import Path
from stat import S_IMODE
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

SETTINGS = 'usr/share/cinnamon/cinnamon-settings/cinnamon-settings.py'
APP = 'usr/lib/linuxmint/mintreport/app.py'
UI = 'usr/share/linuxmint/mintreport/mintreport.ui'
BEFORE = {
    SETTINGS: '515a79d412e4813ee886b356be3f097d77f624a41db45735e632ca3ecfd3dce8',
    APP: 'a5e335b0caef729b3442ba5babe1cd336f375bebecf8062c4204089c3cdd1a1b',
    UI: '779a3cf665b52a7b1ef06049d57e43ca5f3dae6e7579d6573677824f958eaa05',
}
AFTER = {
    SETTINGS: '1f7f91f2f6dc9a6134c3cdf7d20bf699e933c7111d1490a6a7ba29428df0151b',
    APP: 'aa043f79fc86f7597a52df034ec7662dd761557c8ba2d15bcd985c87d6ee2d89',
    UI: 'addb39e9e1b80bf07cb2f86780c1c6c81dc4c4cb465f1da114e634e31d5353ea',
}


def transform(name, data):
    if sha256(data).hexdigest() != BEFORE[name]:
        raise ValueError('Review new source ' + name)
    s = data.decode()
    if name == SETTINGS:
        # Keep GtkIconView's item-activated signal for double click and keyboard.
        s = s.replace('self.side_view[category["id"]].connect("button-release-event", self.button_press, category["id"])',
                      'widget.set_activate_on_single_click(False)')
        s = s[:s.index('    def button_press(')] + s[s.index('    def anyVisibleInCategory('):]
    elif name == APP:
        s = s[:s.index('    def upload_inxi_info(')] + s[s.index('    @xt.run_idle\n    def add_report_to_treeview'):]
        s = ''.join(line for line in s.splitlines(True) if '"button_sysinfo_upload"' not in line)
    elif name == UI:
        pos = s.index('id="button_sysinfo_upload"')
        start = s.rindex('\n', 0, s.rindex('<child>', 0, pos))
        s = s[:start] + s[s.index('\n', s.index('</child>', pos)):]
    if name == UI:
        ElementTree.fromstring(s)
    else:
        compile(s, name, 'exec')
    return s.encode()


def stage(root, verify=False):
    if not root.is_absolute() or root == Path(root.anchor) or root.resolve(strict=True) != root:
        raise ValueError('Offline tree required')
    marker = root.parent / 'INTEGRATED'
    if not verify and (root.parts[-3:] != ('build', 'customos', 'squashfs')
                       or marker.is_symlink() or not marker.is_file()):
        raise ValueError('Expected integrated stage')
    pending = {}
    for name in BEFORE:
        path = root / name
        if path.resolve(strict=True) != path or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError(name)
        data = path.read_bytes()
        if sha256(data).hexdigest() == AFTER[name]:
            continue
        if verify:
            raise ValueError('Unexpected output ' + name)
        result = transform(name, data)
        if sha256(result).hexdigest() != AFTER[name]:
            raise ValueError('Review edit ' + name)
        pending[path] = result
    for path, data in pending.items():
        with TemporaryDirectory(dir=path.parent) as folder:
            tmp = Path(folder) / path.name
            tmp.write_bytes(data)
            tmp.chmod(S_IMODE(path.stat().st_mode))
            tmp.replace(path)
    return len(pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['apply', 'verify'])
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    print('NOVIRA Settings', args.action, stage(args.root, args.action == 'verify'))
