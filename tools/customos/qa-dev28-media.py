"""Create an offline data CD for the diskless Preview 9 trial only."""
import hashlib
import argparse
import io
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'artifacts/toolchain/python'))
import pycdlib

FILES = ('custom/installer/live_poweroff.py', 'custom/desktop/stage_search.py',
         'custom/desktop/search_helpers.js', 'custom/installer/novira-live-medium', 'tools/customos/trial.py')
parser = argparse.ArgumentParser()
parser.add_argument('--usb', action='store_true')
usb = parser.parse_args().usb
if usb:
    FILES = FILES[:-1] + ('tools/customos/trial_usb.py', 'custom/app-center/stage_fonts.py',
                          'custom/app-center/BeVietnamPro-OFL.txt', 'tools/customos/qa_font_dialog.py')
output = ROOT / ('artifacts/qa/dev28-usb-v3.iso' if usb else 'artifacts/qa/dev28-media-v3.iso')
iso = pycdlib.PyCdlib()
iso.new(interchange_level=3, rock_ridge='1.09', vol_ident='NOVIRA_QA28')
sums = ''
for i, name in enumerate(FILES):
    path = ROOT / name
    if path.resolve(strict=True) != path:
        raise ValueError(name)
    data = path.read_bytes()
    sums += hashlib.sha256(data).hexdigest() + '  ' + path.name + '\n'
    iso.add_fp(io.BytesIO(data), len(data), iso_path=f'/QA{i}.BIN;1', rr_name=path.name)
iso.add_fp(io.BytesIO(sums.encode()), len(sums), iso_path='/SUMS.TXT;1', rr_name='SHA256SUMS')
with output.open('xb') as stream:
    iso.write_fp(stream)
iso.close()
print(hashlib.sha256(output.read_bytes()).hexdigest())
