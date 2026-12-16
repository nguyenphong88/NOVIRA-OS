"""Read-only local Linux device inventory. Never load modules or send reports."""
import re
import subprocess
from dataclasses import dataclass

GROUPS = {
    'audio': ('Sound and audio', 'Âm thanh', 'audio-card'),
    'video': ('Display adapters', 'Bộ điều hợp màn hình', 'video-display'),
    'net': ('Network adapters', 'Bộ điều hợp mạng', 'network-wired'),
    'disk': ('Disk drives', 'Ổ đĩa', 'drive-harddisk'),
    'storage': ('Storage controllers', 'Bộ điều khiển lưu trữ', 'drive-harddisk'),
    'input': ('Keyboards and pointers', 'Bàn phím và chuột', 'input-keyboard'),
    'bt': ('Bluetooth', 'Bluetooth', 'bluetooth'),
    'camera': ('Cameras', 'Máy ảnh', 'camera-web'),
    'print': ('Printers', 'Máy in', 'printer'),
    'usb': ('USB controllers and interfaces', 'Bộ điều khiển và giao diện USB', 'drive-removable-media'),
    'system': ('System devices', 'Thiết bị hệ thống', 'computer'),
    'other': ('Other devices', 'Thiết bị khác', 'dialog-question'),
}
STATUS = {
    'bound': ('Driver active', 'Đang dùng driver'),
    'available': ('Module available, unbound', 'Có mô-đun, chưa gắn'),
    'missing': ('No local match', 'Chưa tìm thấy driver cục bộ'),
    'unknown': ('Unknown', 'Chưa xác định'),
}


def clean(value):
    return ' '.join(str(value or '').split())[:120]


def group(bus, code):
    if bus == 'pci':
        if code.startswith('0c03'):
            return 'usb'
        return {'01': 'storage', '02': 'net', '03': 'video', '04': 'audio',
                '06': 'system', '08': 'system', '0c': 'system'}.get(code[:2], 'other')
    if bus == 'usb':
        return {'01': 'audio', '03': 'input', '07': 'print', '08': 'storage',
                '0e': 'camera', 'e0': 'bt'}.get(code[:2], 'usb')
    return {'block': 'disk', 'input': 'input'}.get(bus, 'other')


def resolve(alias):
    if not re.fullmatch(r'(?:pci|usb):[a-zA-Z0-9]{1,220}', alias):
        return None
    try:
        proc = subprocess.run(['/usr/sbin/modprobe', '--resolve-alias', alias],
                              capture_output=True, text=True, timeout=2,
                              env={'LC_ALL': 'C', 'PATH': '/usr/sbin:/usr/bin'})
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode:
        return () if 'not found in directory' in proc.stderr else None
    return tuple(clean(x) for x in proc.stdout.splitlines() if x.strip())


def status(driver, alias, resolver=resolve):
    if driver:
        return 'bound', driver
    matches = resolver(alias)
    if matches is None:
        return 'unknown', ''
    return ('available', ', '.join(matches)) if matches else ('missing', '')


@dataclass(frozen=True)
class Row:
    group: str
    name: str
    bus: str
    state: str
    driver: str


def describe(dev):
    bus = dev.subsystem
    parent = dev
    code = ''
    if bus == 'pci':
        code = dev.attributes.asstring('class').lower().removeprefix('0x')
    elif bus == 'usb':
        if dev.device_type != 'usb_interface':
            return
        code = dev.attributes.asstring('bInterfaceClass').lower()
        parent = dev.parent
    elif bus == 'block':
        if dev.device_type != 'disk' or '/virtual/' in dev.sys_path:
            return
    elif bus == 'input':
        if not dev.sys_name.startswith('event') or '/virtual/' in dev.sys_path:
            return
        parent = dev.parent
    driver = dev.driver
    if bus in ('block', 'input') and not driver:
        driver = next((p.driver for p in dev.ancestors if p.driver), '')
    model = (parent.get('ID_MODEL_FROM_DATABASE') or parent.get('ID_MODEL')
             or parent.get('NAME') or parent.get('ID_PCI_SUBCLASS_FROM_DATABASE'))
    if not model and bus in ('block', 'usb'):
        model = parent.attributes.get('product') or parent.attributes.get('model')
        if model:
            model = model.decode(errors='replace')
    state, module = status(driver, dev.get('MODALIAS', ''))
    return Row(group(bus, code), clean(model).strip('"') or dev.sys_name,
               bus.upper() + '  ' + dev.sys_name, state, clean(module))


def inventory():
    import pyudev
    context = pyudev.Context()
    for bus in ('pci', 'usb', 'block', 'input'):
        for dev in context.list_devices(subsystem=bus):
            try:
                row = describe(dev)
            except (OSError, AttributeError, ValueError, KeyError):
                row = Row('other', dev.sys_name, bus.upper(), 'unknown', '')
            if row:
                yield row
