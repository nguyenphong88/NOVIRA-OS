"""Inventory Debian Wine built-ins, without executing Wine or inspecting home directories."""
from pathlib import Path
import json
import subprocess


def inventory():
    result = {}
    for arch, machine in (('amd64', 'x86_64-windows'), ('i386', 'i386-windows')):
        package = 'libwine:' + arch
        query = subprocess.run(['dpkg-query', '-W', '-f=${Status} ${Version}', package],
                               capture_output=True, text=True, check=False)
        if query.returncode or not query.stdout.startswith('install ok installed '):
            result[arch] = {'status': 'unconfirmed'}
            continue
        files = subprocess.check_output(['dpkg-query', '-L', package], text=True)
        names = {p.name.lower() for p in map(Path, files.splitlines())
                 if p.parent.name == machine and p.is_file()}
        result[arch] = {'version': query.stdout.split()[-1],
                        'wine_builtins_only': {
                            name: name in names for name in (
                                'vcruntime140.dll', 'msvcp140.dll', 'ucrtbase.dll',
                                'd3d9.dll', 'd3d11.dll', 'd3d12.dll', 'd3dx9_43.dll',
                                'dxgi.dll', 'mscoree.dll')}}
    return result


if __name__ == '__main__':
    print(json.dumps(inventory(), sort_keys=True))
