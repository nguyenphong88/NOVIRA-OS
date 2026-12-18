"""Exercise the actual R3 applet sizing method on a copy of the R2 tree."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def check(tree, module):
    sys.path.insert(0, str(module.resolve(strict=True)))
    from stage_panel_scale import FILE, stage
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        path = root / FILE
        path.parent.mkdir(parents=True)
        shutil.copyfile(tree / FILE, path)
        stage(root)
        stage(root)
        stage(root, verify=True)
        subprocess.run(['node', '--check', path], check=True)
        js = path.read_text(encoding='utf-8')
        method = js[js.index('    setActorAttributes(iconSize, metaWindow) {'):
                    js.index('    setIconPadding(panelHeight) {')]
        subprocess.run(['node'], input="""
const assert = require('node:assert/strict');
let height = 40;
const group = {
    actor: {},
    state: {
        isHorizontal: true,
        trigger: key => ({getPanelIconSize: 32, getPanelHeight: height})[key]
    },
    setIcon() { this.rendered = this.iconSize; },
    setIconPadding(h) { assert.equal(h, height); },
    setMargin() {},
""" + method + """
};
// Include the transient mismatch during a monitor scale change in both directions.
for (let n = 0; n < 20; ++n) {
    for (const [h, scale, requested, expected] of [
        [40, 1, 0, 32], [40, 2, 64, 16], [80, 2, 64, 32], [80, 2, 22, 22],
        [50, 2, 0, 20], [80, 1, 64, 32], [40, 1, 0, 32], [24, 1, 32, 19]
    ]) {
        height = h;
        global.ui_scale = scale;
        group.setActorAttributes(requested);
        assert.equal(group.actor.height, h);
        assert.equal(group.rendered, expected);
        assert.ok(group.rendered * scale <= h);
    }
}
group.state.isHorizontal = false;
group.actor.height = 70;
group.setActorAttributes(44);
assert.equal(group.rendered, 44);
assert.equal(group.actor.height, 70);
console.log('Panel geometry: 160 horizontal cases, vertical unchanged');
""", text=True, check=True)


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
