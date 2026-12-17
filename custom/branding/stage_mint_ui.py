"""Undo the inherited product rename in reviewed Mint GUI package files only.

Result pins were collected after comparing restored files to dpkg manifests on
Preview 9. The distribution's mirror, update origin and forums belong to Mint.
Do not claim them as NOVIRA services or edit APT sources, keys or launchers.
"""
import hashlib
from pathlib import Path
import stat
import sys
import tempfile
import xml.etree.ElementTree as ET

RESTORED = {
    'usr/lib/linuxmint/mintSources/mintSources.py': 'e0e7d438354ac5d30d18420e6046247bc4684c69c5542e792a37b81c02f03239',
    'usr/lib/linuxmint/mintUpdate/mintUpdate.py': '1a6a55fc24d3b8bbc2dcc1319811a8f962437abd797c832c5ae22d6ed53df3c3',
    'usr/lib/linuxmint/mintUpdate/rel_upgrade.py': '87e8514a5d5507f66c4b893976e9550cacbb0ad40e1e5739983244b02c28f53b',
    'usr/lib/linuxmint/mintdrivers/mintdrivers.py': 'b0d211a896cf61aca7fb4d3530d5f8aa347f50ad11fdc6953c05f1b01fe492cb',
    'usr/lib/linuxmint/mintwelcome/mintwelcome.py': '091a9ad886b4a037a338ba1a1fde37e91ee89416c1c5f62bab3ef13b4e276a96',
    'usr/share/linuxmint/mintchat/mintchat.ui': '5efd566db562f52c8dba487575482c2a20c07ce7a39ef75b407f4caa135fb14c',
    'usr/share/linuxmint/mintdrivers/main.ui': '3af203666ad2cf852e3a6e5830200cb99f3cb330161912e8f8275adf3f3a2103',
    'usr/share/linuxmint/mintupdate/main.ui': 'e00638f8f76311f545ae196a1dab7f91e089c19c0d313383cd948416876297ee',
    'usr/share/linuxmint/mintwelcome/mintwelcome.ui': 'cc66a901970e6421efd85be42eb6acaf1eed97f226442d5575459272806b177d',
}


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline tree required')
    pending = {}
    for name, pin in RESTORED.items():
        path = root / name
        if not path.is_file() or path.resolve(strict=True) != path:
            raise ValueError('Expected regular file ' + name)
        current = path.read_bytes()
        original = current.replace(b'CaramOS', b'Linux Mint')
        if hashlib.sha256(original).hexdigest() != pin:
            raise ValueError('Review updated Mint package ' + name)
        if path.suffix == '.ui':
            ET.fromstring(original)
        else:
            compile(original, name, 'exec')
        if current != original:
            pending[path] = original
    for path, data in pending.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            target = Path(tmp) / path.name
            target.write_bytes(data)
            target.chmod(stat.S_IMODE(path.stat().st_mode))
            target.replace(path)
    return len(pending)


if __name__ == '__main__':
    print('Mint component files restored:', stage(Path(sys.argv[1])))
