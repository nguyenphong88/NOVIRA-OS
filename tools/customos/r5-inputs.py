"""Create local R5 build inputs from pinned commits and previously verified packages."""
import argparse
from hashlib import sha256
import io
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]
# Exact qa1 source, also reachable without the independent Bridge worktree.
R5_INVENTORY = '7b22ca14db75bc1f638583768c6bf761f875545d'
APP_CENTER = '2ff73bb661424c253ba75f758a4896db6b18abd5'
DEBS = {
    'customos-app-catalog_0.1.4~dev1_all.deb': '45421a4757e1430f666b9d0a55d51fc0be9d59fea44e9b0b998e8b0fa7a81688',
    'customos-desktop-defaults_0.1.12~dev1_all.deb': 'b5350aab60e1bcf8a4c9563c4fc5810d4d53642d5220c022dd176d4e709f62bc',
    'customos-update-isolation_0.1.2~dev1_all.deb': '79f08b577b7da06165a2b80f52c41d9325ce6f9937bf41cf6346dd901b190506',
    'novira-login_0.1~qa2_amd64.deb': '9f871a3d21698084a00b30eb31c4fb01fa49b58006b70139a28e9228a84478ff',
}


def put(archive, name, data, digest=None):
    if digest and sha256(data).hexdigest() != digest:
        raise ValueError('Unverified input: ' + name)
    entry = tarfile.TarInfo(name)
    entry.size = len(data)
    archive.addfile(entry, io.BytesIO(data))


def git_tree(archive, root, ref, prefix, paths):
    data = subprocess.check_output(['git', '-c', 'core.autocrlf=false', 'archive',
                                    '--format=tar', ref, '--', *paths], cwd=root)
    with tarfile.open(fileobj=io.BytesIO(data)) as source:
        for item in source:
            if item.isfile():
                put(archive, prefix + item.name, source.extractfile(item).read())


def prepare(out):
    out.mkdir(parents=True, exist_ok=False)
    with tarfile.open(out / 'source.tgz', 'x:gz') as archive:
        git_tree(archive, ROOT, 'c20d0478d7d993c3e5f1a4db61fe416c8422bb6f', '', [
            'custom', 'config/includes.chroot/etc/skel/Desktop/nemo.desktop',
            'packages/caramos-ota/etc/apt/sources.list.d/caramos-ppa.sources',
            'tools/customos/guest-r5-apps.sh'])
        git_tree(archive, ROOT / 'packages/caramos-app-center', APP_CENTER,
                 'packages/caramos-app-center/', ['usr/lib/python3', 'usr/share/caramos-app-center/catalog.json',
                                                'usr/share/applications/caramos-app-center.desktop'])
        helper = subprocess.check_output(
            ['git', 'show', R5_INVENTORY + ':custom/app-center/inventory/appcenter_v1.py'], cwd=ROOT)
        put(archive, 'appcenter_v1.py', helper, '7c7e45d428af68c85d465f64ae319c37c68ec682052c27df1a092243e7f510c1')
    artifacts = ROOT / 'artifacts/customos'
    with tarfile.open(out / 'packages.tar', 'x') as archive:
        for name, digest in DEBS.items():
            put(archive, 'incoming/' + name, (artifacts / 'after-r3b-internal' / name).read_bytes(), digest)
        bridge = artifacts / 'R3B-Zalo-lab21/novira-windows-bridge_0.1~lab12.21_amd64.deb'
        put(archive, 'novira-windows-bridge.deb', bridge.read_bytes(),
            '57c3fc26a2696b45d0ea832103471d35b4573a493e4a936ba6c943c015149555')
    for file in sorted(out.iterdir()):
        print(sha256(file.read_bytes()).hexdigest(), file.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    prepare(parser.parse_args().out)
