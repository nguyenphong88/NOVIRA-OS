"""Remove the fixed horizontal taskbar geometry from the audited R2 applet."""
import argparse
import hashlib
from pathlib import Path

FILE = 'usr/share/cinnamon/applets/grouped-window-list@cinnamon.org/appGroup.js'
ORIGINAL = '413b18bfcd6fa2e116414f7b1cb3e575f44db22df6b912927fa804611774a6e6'
EDITS = (
    ('this.iconSize = this.state.isHorizontal ? 32 * global.ui_scale : iconSize;',
     'this.iconSize = iconSize;'),
    ('this.actor.height = 40 * global.ui_scale;',
     '''// NOVIRA: panel height is physical, the icon API takes logical pixels.
            const logicalHeight = panelHeight / Math.max(1, global.ui_scale);
            this.iconSize = Math.max(1, Math.min(iconSize || 32, 32, Math.floor(logicalHeight * 0.8)));
            this.actor.height = panelHeight;'''),
)


def stage(root, verify=False):
    root = root.resolve(strict=True)
    target = root / FILE
    if root == Path(root.anchor) or target.resolve(strict=True) != target or not target.is_file():
        raise ValueError('Expected an offline Cinnamon tree')
    source = target.read_bytes().decode('utf-8')
    original = source
    for before, after in EDITS:
        original = original.replace(after, before)
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL:
        raise ValueError('Unexpected applet revision, review sizes before staging')
    result = original
    for before, after in EDITS:
        if result.count(before) != 1:
            raise ValueError('Unexpected geometry')
        result = result.replace(before, after)
    if source == result:
        return
    if verify or source != original or target.stat().st_nlink != 1:
        raise ValueError('Unexpected panel scale state')
    target.write_bytes(result.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    stage(args.root, args.verify)
