"""App-scoped session. Only the parent owns Internet sockets and the grant."""
from contextlib import closing
from dataclasses import dataclass
import hashlib
import json
import select
import socket
import sqlite3
import ssl
import subprocess
import tempfile
import time

from bridge_policy import Policy, Target, private_store
from bridge_updates import stable_id
from office_bundle import ZALO_SETUP
from zalo_proxy import LOGIN, ORIGINS, END, DENIED_END, HEADER, LIMIT, Link, SLOTS, matches

CA = '/etc/ssl/certs/ca-certificates.crt'
HELPER = '/usr/lib/novira-windows-bridge/zalo_proxy.py'
MIB_PER_MINUTE = 32
BYTE_LIMIT = MIB_PER_MINUTE * 1024**2
APP = stable_id(ZALO_SETUP)
RELEASE = '7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641'
PROGRAM = 'users/wine/AppData/Local/Programs/Zalo'
MAIN = PROGRAM + '/Zalo-26.11.12/Zalo.exe'
ERRORS = (OSError, ValueError, EOFError, sqlite3.Error, subprocess.SubprocessError)


@dataclass(frozen=True)
class Login:
    app: str = APP
    purpose: str = 'internet'
    release_sha: str = RELEASE

    @property
    def fingerprint(self):
        # A remembered short QR grant must never become a session grant.
        fields = ('session-v2', self.app, self.purpose, ZALO_SETUP, self.release_sha, MAIN,
                  '11.7', '443', 'read-only-program', str(BYTE_LIMIT), *ORIGINS)
        return hashlib.sha256('\0'.join(fields).encode()).hexdigest()


def route(ip):
    routes = json.loads(subprocess.check_output(
        ['/usr/sbin/ip', '-j', '-4', 'route', 'get', 'fibmatch', ip],
        timeout=1, stderr=subprocess.DEVNULL, env={'LC_ALL': 'C'}))
    if not isinstance(routes, list) or len(routes) != 1 or not isinstance(routes[0], dict):
        raise ValueError('Route')
    r = routes[0]
    if (r.get('dst') != 'default' or r.get('type', 'unicast') != 'unicast'
            or not r.get('gateway') or r['gateway'] == ip or not r.get('dev')
            or r['dev'] == 'lo' or 'encap' in r or 'nexthops' in r):
        raise ValueError('Route')
    return r['dev'], r['gateway']


def dial(endpoint):
    target, path = endpoint
    if route(target.address) != path:
        raise ValueError('Route changed')
    peer = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        peer.settimeout(2)
        peer.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, path[0].encode() + b'\0')
        addr = target.address, 443
        peer.connect(addr)
        if peer.getpeername() != addr or route(target.address) != path:
            raise ValueError('Peer')
        return peer
    except BaseException:
        peer.close()
        raise


def verify_endpoint(host, active):
    if host not in ORIGINS or not active():
        raise ValueError('Unapproved')
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_verify_locations(CA)
    answers = socket.getaddrinfo(host + '.', 443, socket.AF_INET, socket.SOCK_STREAM)
    targets = [Target(host, a[4][0]) for a in answers]
    if not targets or not active():
        raise ValueError('DNS')
    endpoint = targets[0], route(targets[0].address)
    with dial(endpoint) as raw:
        if not active():
            raise ValueError('Revoked')
        with ctx.wrap_socket(raw, server_hostname=host):
            return endpoint


def preflight(active):
    return [verify_endpoint(host, active) if i < len(LOGIN) else None
            for i, host in enumerate(ORIGINS)]


def relay(channel, pins, active, report=None):
    """No TLS decryption. A partial frame must never prevent a revocation check."""
    link = Link(channel)
    channel.settimeout(.25)
    peers = {}
    buf = bytearray()
    sent = received = opens = 0
    now = time.monotonic()
    check, reset = now + 2, now + 60
    refresh = [now + 60 if pin is not None else 0 for pin in pins]

    def disconnect(slot, origin):
        if slot in peers:
            peers.pop(slot)[1].close()
        refresh[origin] = 0
        link.put(slot, origin, b'')

    try:
        while active():
            now = time.monotonic()
            # Bound traffic per minute, not the lifetime of the user's session.
            if now >= reset:
                sent = received = opens = 0
                reset = now + 60
            if now >= check:
                checked = {}
                for slot, (origin, peer, endpoint) in list(peers.items()):
                    target, path = endpoint
                    try:
                        if target.address not in checked:
                            checked[target.address] = route(target.address)
                        if checked[target.address] != path:
                            raise ValueError('Route changed')
                    except (OSError, ValueError, subprocess.SubprocessError):
                        disconnect(slot, origin)
                check = now + 2
            ready = select.select([channel, *(p for _, p, _ in peers.values())], [], [], .15)[0]
            for slot, (origin, peer, _) in list(peers.items()):
                if peer not in ready:
                    continue
                try:
                    data = peer.recv(LIMIT)
                except OSError:
                    disconnect(slot, origin)
                    continue
                received += len(data)
                if received > BYTE_LIMIT or not active():
                    return False
                link.put(slot, origin, data)
                if not data:
                    peers.pop(slot)[1].close()
            if channel not in ready:
                continue
            chunk = channel.recv(LIMIT)
            if not chunk:
                return False
            buf.extend(chunk)
            while len(buf) >= HEADER.size:
                slot, origin, n = HEADER.unpack_from(buf)
                if slot == END[0] and n == 0 and origin in (END[1], DENIED_END[1]):
                    if report is not None and origin == DENIED_END[1]:
                        report.add('Có yêu cầu ngoài danh sách hoặc sai định dạng bị từ chối.')
                    return True
                if slot >= SLOTS - 1 or origin >= len(ORIGINS) or n > LIMIT:
                    return False
                if len(buf) < HEADER.size + n:
                    break
                data = bytes(buf[HEADER.size:HEADER.size + n])
                del buf[:HEADER.size + n]
                sent += n + HEADER.size
                if sent > BYTE_LIMIT or not active():
                    return False
                if slot in peers and peers[slot][0] != origin:
                    return False
                if not data:
                    if slot in peers:
                        peers.pop(slot)[1].close()
                        link.put(slot, origin, b'')
                    continue
                if slot not in peers:
                    opens += 1
                    if opens > 64 or not matches(data, origin) or not active():
                        return False
                    try:
                        if time.monotonic() >= refresh[origin]:
                            pins[origin] = verify_endpoint(ORIGINS[origin], active)
                            refresh[origin] = time.monotonic() + 60
                        if not active():
                            return False
                        peer = dial(pins[origin])
                    except (OSError, ValueError, subprocess.SubprocessError):
                        if report is not None:
                            report.add('Không kết nối được ' + ORIGINS[origin])
                        disconnect(slot, origin)
                        continue
                    if report is not None:
                        report.add('Đã nối TCP ' + ORIGINS[origin])
                    peers[slot] = origin, peer, pins[origin]
                    peer.settimeout(.25)
                if not active():
                    return False
                try:
                    peers[slot][1].sendall(data)
                except OSError:
                    disconnect(slot, origin)
    finally:
        for _, peer, _ in peers.values():
            peer.close()
    return False


def launch(args, filter_fn, pins, active, dialog, report=None):
    with tempfile.TemporaryFile() as stream:
        filter_fn(stream)
        fd = stream.fileno()
        parent, child = socket.socketpair()
        with parent, child:
            if not active():
                raise ValueError('Expired')
            process = subprocess.Popen([args[0], '--seccomp', str(fd), *args[1:]],
                                       stdin=child, stdout=child, stderr=subprocess.DEVNULL,
                                       pass_fds=(fd,))
            child.close()
            try:
                try:
                    ok = relay(parent, pins, active, report)
                except ERRORS:
                    ok = False
                parent.close()
                if not ok and process.poll() is None:
                    dialog('Đã ngắt Internet do thu hồi quyền, vượt giới hạn hoặc lỗi kết nối. '
                           'Zalo vẫn có thể chạy ngoại tuyến. Để thử lại, thoát bằng Ctrl+Q rồi mở từ lối tắt.')
            finally:
                parent.close()
                rc = process.wait()
            if rc:
                raise ValueError('Zalo đã thoát hoặc lỗi khởi động. Không tự mở lại.')


def command(prefix, args):
    from bridge_policy import guard_offline
    guard_offline(args)
    i = args.index('/usr/bin/python3')
    app = args[i:]
    dest = '/home/user/prefix/drive_c/'
    root = prefix / 'drive_c' / PROGRAM
    if (prefix.name != ZALO_SETUP or root.resolve(strict=True) != root or not root.is_dir()
            or len(app) != 7 or app[:4] != ['/usr/bin/python3', '-I', '-S', '-c']
            or '/opt/wine-devel/bin/wineserver' not in app[4]
            or args[args.index('--bind') + 1] != str(prefix)
            or app[-2:] != ['/opt/wine-devel/bin/wine', dest + MAIN]
            or any(arg.startswith('--proxy') for arg in args)):
        raise ValueError('Unexpected launch')
    return guard_offline(args[:i] + ['--ro-bind', str(root), dest + PROGRAM,
                                    '--ro-bind', CA, CA, '/usr/bin/python3', '-ISB', HELPER,
                                    *app, '--proxy-server=http://127.0.0.1:18881'])


def prompt(Gtk, remembered, notice, options):
    window = Gtk.MessageDialog(text='Mở Zalo PC 26.11.12 (x86)?')
    window.format_secondary_text(
        notice + 'SHA-256 ' + RELEASE + '\nChưa xác minh chữ ký. Dùng chung X11.\n'
        f'Cho phép Zalo và tiến trình con dùng TLS 443 đến {len(ORIGINS)} máy chủ bên dưới trong phiên này. '
        'Có thể gửi IP và thông tin thiết bị hoặc kiểm tra phiên bản. '
        'Đang thử đăng nhập, nhắn tin và gửi nhận tệp. Chưa hỗ trợ gọi. '
        f'Giới hạn mỗi phút 64 kết nối mới, {MIB_PER_MINUTE} MiB mỗi chiều. '
        'Thư mục cài chỉ đọc. Không cấp thêm quyền tệp, thiết bị hoặc tự cập nhật.\n'
        'Thu hồi trong NOVIRA Windows Bridge → Zalo → Quyền Zalo.'
        + ('\nĐã ghi nhớ cho bản này.' if remembered else ''))
    hosts = Gtk.Expander(label='Xem danh sách máy chủ')
    label = Gtk.Label(label=', '.join(ORIGINS))
    label.set_line_wrap(True)
    label.set_max_width_chars(56)
    hosts.add(label)
    diagnostic = Gtk.CheckButton(label='Khi thoát, xem kết quả kết nối của phiên này (không lưu)')
    for widget in (hosts, diagnostic):
        window.get_content_area().pack_start(widget, False, False, 3)
        widget.show_all()
    window.add_button('Hủy', 0)
    window.add_button('Mở ngoại tuyến', 1)
    window.add_button('Dùng quyền đã nhớ' if remembered else 'Internet phiên này', 2)
    window.add_button('Thu hồi' if remembered else 'Cho phép và ghi nhớ', 3)
    window.set_default_response(1)
    try:
        result = window.run()
        options['report'] = diagnostic.get_active()
        return {1: 'offline', 2: 'once', 3: 'revoke' if remembered else 'remember'}.get(result, 'cancel')
    finally:
        window.destroy()
        while Gtk.events_pending():
            Gtk.main_iteration()


def decide(policy, ask):
    choice = None

    def choose(rule):
        nonlocal choice
        choice = ask(False)
        return choice

    lease = policy.request(APP, 'internet', choose)
    if choice is None and lease:
        choice = ask(True)
        if choice != 'once':
            policy.close(lease)
            if choice == 'revoke':
                policy.revoke(APP, 'internet')
            lease = None
    return choice, lease


def manage(folder, dialog):
    try:
        with closing(private_store(folder)) as db:
            policy = Policy(db, [Login()])
            status = 'Đã ghi nhớ' if policy.remembered(APP, 'internet') else 'Không ghi nhớ'
            if dialog(status + ' quyền Internet cho Zalo PC 26.11.12. Thu hồi cả quyền một lần '
                      'và ngắt kênh đang dùng? Zalo sẽ tiếp tục chạy ngoại tuyến.', True):
                policy.revoke(APP, 'internet')
                dialog('Đã thu hồi quyền Internet của Zalo.')
    except ERRORS:
        dialog('Không xác minh được việc thu hồi. Hãy thoát Zalo bằng Ctrl+Q.')


def open_login(prefix, Gtk, notice, dialog, prepare, lock, filter_fn):
    """Return True only for an explicit offline launch, before any Popen."""
    try:
        with closing(private_store(prefix.parent / 'permissions')) as db:
            policy = Policy(db, [Login()])
            options = {}
            choice, lease = decide(policy, lambda saved: prompt(Gtk, saved, notice, options))
            if not lease:
                if choice in ('once', 'remember'):
                    dialog('Quyền đã thay đổi. Chưa mở Zalo.')
                return choice == 'offline'
            try:
                def active():
                    return policy.active(lease)

                with lock(prefix):
                    args = command(prefix, prepare())
                    pins = preflight(active)
                    report = set() if options.get('report') else None
                    launch(args, filter_fn, pins, active, dialog, report)
                if report is not None:
                    dialog('Kết nối TCP trong phiên Zalo. Chưa xác nhận giao dịch.\n' +
                           ('\n'.join(sorted(report)) or 'Chưa ghi nhận kết nối.'))
            finally:
                policy.close(lease)
    except ERRORS:
        dialog('Internet giới hạn không khả dụng hoặc Zalo đã thoát. Không tự chạy lại. '
               'Có thể mở lại và chọn ngoại tuyến.')
    return False
