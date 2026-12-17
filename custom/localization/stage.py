"""Apply audited Cinnamon autostart changes only to the development ISO staging tree."""
import argparse
import hashlib
from pathlib import Path
import tempfile

PINS = {
    'org.fcitx.Fcitx5.desktop': 'ed4e0cdf14610690000fc862f858976924b8ffbfc675c7ce9f3943b4d5c522e8',
    'caramos-fcitx5-lotus-enable.desktop': '43ea2a562e915557feab0a6480af334c0de5e4ef88e0eed87b48b539c692035c',
}
WRAPPER = 'usr/local/bin/novira-input-session'
R2_LOTUS = 'fc0153998e087a1ab93b7e5dc73c1b2035c1c909da6cec83d78fcea80b8eb00e'
PREVIEW2_WRAPPER = '36355c85bcdcc2417b004c7ea315ef5ec7f0b0d6dd5f1683c65a11776f22d3f8'
VENDOR = 'caramos-fcitx5-lotus-enable.desktop'
PREVIEW2_VENDOR = '1f2b8bc025edd5feb8d10951720772bded1c340bcb6236c109eb52009b8f39b0'
UPDATED = {
    'org.fcitx.Fcitx5.desktop': '5619bf116a3f96181d7ab04e33085b9202361f40bca4a344f1aaf4dd08ce5d50',
    VENDOR: '724b3d00b7021748d601a9997c68ce4eebeb01c665d85e724bd044536f13f855',
}


def plan(name, data):
    digest = hashlib.sha256(data).hexdigest()
    if digest == UPDATED[name]:
        return data
    if digest != PINS[name] and not (name == VENDOR and digest == PREVIEW2_VENDOR):
        raise ValueError('Unknown input method autostart: ' + name)
    desktops = b'OnlyShowIn=X-Cinnamon;GNOME;MATE;XFCE;LXQt;KDE;'
    if name.startswith('caramos-'):
        # The vendor helper invokes ibus exit, which can reach Fcitx via its IBus frontend.
        data = data.replace(desktops, desktops.replace(b'X-Cinnamon;', b''))
        return data.replace(b'Exec=/usr/local/bin/caramos-fcitx5-lotus-enable',
                            b'Exec=/' + WRAPPER.encode() + b' --vendor')
    data = data.replace(b'Exec=fcitx5 -d --replace', b'Exec=/' + WRAPPER.encode())
    data = data.replace(desktops, b'OnlyShowIn=X-Cinnamon;')
    return b''.join(line for line in data.splitlines(keepends=True)
                    if not line.startswith((b'X-GNOME-Autostart-Phase=', b'X-GNOME-Provides=')))


def plan_lotus_menu(data):
    # Lotus 7.1 exposes ModeMenuKey as List|Key. A scalar disables the menu.
    if hashlib.sha256(data).hexdigest() != R2_LOTUS:
        return data
    return data.replace(b'ModeMenuKey="grave"\n', b'') + b'\n[ModeMenuKey]\n0=grave\n'


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline staging only')
    wrapper = root / WRAPPER
    if wrapper.parent.resolve(strict=True) != wrapper.parent or wrapper.is_symlink():
        raise ValueError('Untrusted wrapper path')
    script = Path(__file__).with_name(wrapper.name).read_bytes()
    if wrapper.exists():
        previous = wrapper.read_bytes()
        if previous != script and hashlib.sha256(previous).hexdigest() != PREVIEW2_WRAPPER:
            raise ValueError('Unknown wrapper')
    files = {wrapper: (script, 0o755)}
    lotus = root / 'etc/skel/.config/fcitx5/conf/lotus.conf'
    if lotus.resolve() != lotus:
        raise ValueError('Unexpected Lotus configuration path')
    if lotus.is_file():
        original = lotus.read_bytes()
        updated = plan_lotus_menu(original)
        if updated != original:
            files[lotus] = (updated, 0o644)
    # Preserve the default locale without forcing Vietnamese after a session change.
    locale = root / 'etc/locale.conf'
    if locale.resolve() == locale and locale.is_file() and locale.read_bytes() == b'LANG=vi_VN.UTF-8\nLANGUAGE=vi_VN:vi\n':
        files[locale] = (b'LANG=vi_VN.UTF-8\n', 0o644)
    # Live already has a branded ubiquity.desktop. Keep the helper callable.
    helper = root / 'usr/share/applications/customos-installer.desktop'
    if helper.resolve() != helper:
        raise ValueError('Unexpected installer launcher path')
    if helper.is_file():
        data = helper.read_bytes()
        if hashlib.sha256(data).hexdigest() == '1c0ede8088eeb0b233876988da12bb20bbbec23e5918a89cbf131f4d2db90c27':
            files[helper] = (data.replace(b'[Desktop Entry]', b'[Desktop Entry]\nNoDisplay=true')
                             .replace(b'Install CustomOS', b'System Installer')
                             .replace('Cài đặt CustomOS'.encode(), 'Trình cài đặt hệ thống'.encode()), 0o644)
        elif b'\nNoDisplay=true\n' not in data:
            raise ValueError('Unrecognized installer launcher')
    for name in PINS:
        path = root / 'etc/xdg/autostart' / name
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError('Unexpected autostart path')
        files[path] = (plan(name, path.read_bytes()), 0o644)
        if hashlib.sha256(files[path][0]).hexdigest() != UPDATED[name]:
            raise ValueError('Unexpected Cinnamon autostart output')
    for dst, (payload, mode) in files.items():
        with tempfile.TemporaryDirectory(dir=dst.parent) as d:
            tmp = Path(d) / dst.name
            tmp.write_bytes(payload)
            tmp.chmod(mode)
            tmp.replace(dst)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs', type=Path, required=True)
    stage(parser.parse_args().rootfs)
