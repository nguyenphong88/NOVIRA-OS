"""Read-only OVMF branding check for fresh NOVIRA QA installs, not migrations."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
BOOT = re.compile(r'BdsDxe: starting Boot[0-9A-Fa-f]{4} "([^"]+)" from HD\(\d+,GPT,[^)]+\)/([^\r\n]+)')


def check(config, serial, brand):
    if (config.get('boot') != 'installed' or config.get('firmware') != 'uefi'
            or config.get('bootIsoAttached') is not False or config.get('reviewMedia')
            or config.get('directKernelDebug') is not False):
        raise ValueError('Require a UEFI disk-only QA run without review media')
    matches = BOOT.findall(serial)
    if len(matches) != 1:
        raise ValueError('Need exactly one GPT launch in the serial log')
    label, path = matches[0]
    return {'firmware_label': label, 'loader': path, 'expected_brand': brand,
            'label_matches': label == brand,
            'loader_matches': path.casefold() == f'\\EFI\\{brand}\\shimx64.efi'.casefold()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    parser.add_argument('serial', type=Path)
    args = parser.parse_args()
    brand = json.loads((ROOT / 'custom/branding/brand.json').read_text(encoding='utf-8'))
    try:
        result = check(json.loads(args.config.read_text(encoding='utf-8-sig')),
                       args.serial.read_text(errors='replace', encoding='utf-8'), brand['product_name'])
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result['label_matches'] and result['loader_matches'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
