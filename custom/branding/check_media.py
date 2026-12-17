"""Read-only checks for a NOVIRA ISO tree and its unpacked Live filesystem."""
import argparse
from hashlib import sha256
from pathlib import Path

from apply_boot import LIVE_CONFIGS, hide_oem_entry, live_identity
from generate import read_brand
from stage_efi import read, stage
from stage_mint_ui import RESTORED


def check(tree, root, brand, hide_oem=False):
    root = root.resolve(strict=True)
    tree = tree.resolve(strict=True)
    stage(root, brand, check=True, live=True)
    for name, pin in RESTORED.items():
        if sha256(read(root, name)).hexdigest() != pin:
            raise ValueError('Mint component has drifted: ' + name)
    for name in LIVE_CONFIGS:
        text = read(tree, name).decode('utf-8')
        if hide_oem and hide_oem_entry(text, name) != text:
            raise ValueError('Unexpected OEM installer in ' + name)
        if live_identity(text, brand['product_name']) != text:
            raise ValueError('Old Casper identity in ' + name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('iso_tree', type=Path)
    parser.add_argument('rootfs', type=Path)
    parser.add_argument('--hide-oem', action='store_true')
    args = parser.parse_args()
    check(args.iso_tree, args.rootfs, read_brand(Path(__file__).with_name('brand.json')), args.hide_oem)
    print('Checked GRUB installer inputs, console, Mint components and Live identity')
