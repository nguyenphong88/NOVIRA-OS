"""Opt-in, one offline iTaxViewer session. Never publish Wine's PDF bytes directly."""
from contextlib import contextmanager, nullcontext
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import threading

import office_bundle as office

# The Java viewer writes two Temp files during Print and removes them when it exits.
# Match only the fixed read-only transfer basename, never scan recursively.
PRINT_NAME = re.compile(r'(hso)?mau[0-9]{10,20}\.pdf', re.ASCII | re.I)
MAX_PDF = 8 * 1024**2
MAX_PAGES = 4


def _check(st):
    if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or not 4096 <= st.st_size <= MAX_PDF
            or (os.name == 'posix' and st.st_uid != os.getuid())):
        raise ValueError('Tệp in chưa sẵn sàng.')
    return office.file_identity(st)


def _read(path):
    key = _check(path.lstat())
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    with os.fdopen(os.open(path, flags), 'rb') as fp:
        if _check(os.fstat(fp.fileno())) != key:
            raise ValueError('Tệp in đã đổi.')
        raw = fp.read(key[2] + 1)
        if (len(raw) != key[2] or _check(os.fstat(fp.fileno())) != key or _check(path.lstat()) != key
                or not raw.startswith(b'%PDF-') or not raw.rstrip().endswith(b'%%EOF')):
            raise ValueError('Bản in chưa hoàn chỉnh.')
    return key, raw


class PrintJob:
    def __init__(self, prefix):
        if prefix.name != office.ITAX.sha256:
            raise ValueError('Sai ứng dụng in.')
        self.folder = prefix / 'drive_c/users/wine/AppData/Local/Temp'
        if self.folder.resolve(strict=True) != self.folder:
            raise ValueError('Thư mục in không hợp lệ.')
        self.identity = self.folder.stat()
        self.existing = self._names(self.folder)
        self.seen = {}
        self.last = {}
        self.stable = {}
        self.error = False

    @staticmethod
    def _names(folder):
        names = set()
        for i, path in enumerate(folder.iterdir()):
            if i >= 1024:
                raise ValueError('Quá nhiều tệp tạm để xác minh bản in.')
            if PRINT_NAME.fullmatch(path.name):
                names.add(path.name)
        return names

    def poll(self):
        fd = None
        try:
            folder = self.folder
            if os.name == 'posix':
                fd = os.open(folder, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
                folder = Path('/proc/self/fd') / str(fd)
            if not os.path.samestat(folder.stat(), self.identity):
                raise ValueError('Thư mục in đã đổi.')
            for name in self._names(folder) - self.existing:
                role = 'hso' if PRINT_NAME.fullmatch(name)[1] else 'mau'
                if self.seen.setdefault(role, name) != name:
                    self.error = True
                    return
                try:
                    path = folder / name
                    if role in self.stable and _check(path.lstat()) == self.last[role][0]:
                        continue
                    key, data = _read(path)
                except (ValueError, OSError):
                    self.stable.pop(role, None)
                    self.last.pop(role, None)
                    continue
                if self.last.get(role) == (key, data):
                    self.stable[role] = data
                else:
                    self.stable.pop(role, None)
                    self.last[role] = key, data
        except (OSError, ValueError, RuntimeError):
            self.error = True
        finally:
            if fd is not None:
                os.close(fd)

    def result(self):
        if self.error or len(self.stable) != 2:
            raise ValueError('Không thu được đúng một cặp PDF hoàn chỉnh. '
                             'Mở lại mẫu, bấm In một lần rồi chờ hoàn tất trước khi đóng iTaxViewer.')
        return tuple(self.stable[k] for k in ('mau', 'hso'))

    @contextmanager
    def watch(self):
        done = threading.Event()

        def monitor():
            while not done.wait(.6) and not self.error:
                self.poll()

        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
        try:
            yield
        finally:
            done.set()
            thread.join()


def _tool(program, args, data, limit):
    # Only an anonymous stdin/stdout pair crosses this namespace. No display, prefix or desktop.
    command = ['/usr/bin/prlimit', '--as=536870912', '--cpu=40', '--fsize=' + str(limit), '--',
               '/usr/bin/bwrap', '--unshare-all', '--new-session', '--die-with-parent', '--clearenv',
               '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
               '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--chdir', '/tmp', program, *args, '-']
    try:
        with tempfile.TemporaryFile(dir='/dev/shm') as out:
            subprocess.run(command, input=data, stdout=out, stderr=subprocess.DEVNULL, check=True, timeout=90)
            out.seek(0)
            result = out.read(limit)
            if len(result) < limit:
                return result
    except (OSError, subprocess.SubprocessError):
        pass
    raise ValueError('Không tạo được bản xem trước. Kiểm tra poppler-utils và dung lượng trống.')


def _pages(info):
    pages = re.findall(rb'^Pages:[ \t]+([1-4])$', info, re.M)
    if any(len(re.findall(rb'^' + field + b':', info, re.M)) != 1
           for field in (b'Pages', b'Page size', b'JavaScript', b'Encrypted')):
        raise ValueError('Thông tin bản in không rõ ràng.')
    if len(pages) != 1 or any(len(re.findall(expr, info, re.M)) != 1 for expr in (
            rb'^Encrypted:[ \t]+no$', rb'^JavaScript:[ \t]+no$',
            rb'^Page size:[ \t]+59[45](?:\.\d+)? x 84[12](?:\.\d+)? pts \(A4\)$')):
        raise ValueError('Chỉ hỗ trợ bản thử A4 dọc, tối đa bốn trang không mã hóa hoặc script.')
    return int(pages[0])


def _pixels(ppm):
    # Only fixed raw pixels reach Pillow. No PDF parser in the launcher context.
    from PIL import Image
    header = re.match(rb'P6\n([0-9]{4}) ([0-9]{4})\n255\n', ppm)
    if header:
        w, h = int(header[1]), int(header[2])
        if (1188 <= w <= 1192 and 1682 <= h <= 1686 and len(ppm) == header.end() + w*h*3):
            return Image.frombytes('RGB', (w, h), ppm[header.end():])
    raise ValueError('Kích thước trang in không hợp lệ.')


def render(pair):
    if len(pair) != 2:
        raise ValueError('Thiếu bản in.')
    result = []
    for pdf in pair:
        n = _pages(_tool('/usr/bin/pdfinfo', [], pdf, 65536))
        pages = []
        for page in range(1, n + 1):
            args = ['-f', str(page), '-l', str(page), '-singlefile', '-r', '144']
            pages.append(_pixels(_tool('/usr/bin/pdftoppm', args, pdf, 7*1024**2)))
        result.append(pages)
    return result


def save(home, name, pages):
    """Create a private file only on confirmation. Linking never replaces an existing file."""
    if not re.fullmatch(r'[\w-][\w -]{0,79}\.pdf', name) or not 1 <= len(pages) <= MAX_PAGES:
        raise ValueError('Dùng tên ngắn gồm chữ, số, khoảng trắng, dấu gạch và đuôi .pdf.')
    folder = home / 'NOVIRA-PDF'
    if home.resolve(strict=True) != home:
        raise ValueError('Thư mục cá nhân không hợp lệ.')
    folder.mkdir(mode=0o700, exist_ok=True)
    st = folder.lstat()
    if (not stat.S_ISDIR(st.st_mode) or folder.resolve(strict=True) != folder
            or (os.name == 'posix' and (st.st_uid != os.getuid() or st.st_mode & 0o077))):
        raise ValueError('Cần thư mục NOVIRA-PDF riêng của bạn.')
    anchor = nullcontext(folder)
    if os.name == 'posix':
        anchor = _private_dir(folder, st)
    with anchor as dest:
        digest = _write(dest, name, pages)
    return folder / name, digest


@contextmanager
def _private_dir(folder, st):
    fd = os.open(folder, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        if not os.path.samestat(os.fstat(fd), st):
            raise ValueError('Thư mục lưu đã đổi.')
        yield Path('/proc/self/fd') / str(fd)
        os.fsync(fd)
    finally:
        os.close(fd)


def _write(folder, name, pages):
    with tempfile.NamedTemporaryFile(dir=folder, prefix='.novira-', mode='w+b') as out:
        pages[0].save(out, format='PDF', save_all=True, append_images=pages[1:],
                      resolution=144.0, quality=95, title='NOVIRA', author='')
        out.flush()
        os.fsync(out.fileno())
        if not 0 < out.tell() < 32 * 1024**2:
            raise ValueError('Bản in vượt giới hạn.')
        out.seek(0)
        digest = hashlib.file_digest(out, 'sha256').hexdigest()
        try:
            os.link(out.name, folder / name)
        except FileExistsError:
            raise ValueError('Tên tệp đã có. Hãy chọn tên khác.') from None
    return digest


def offer(pair, home):
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('GdkPixbuf', '2.0')
    from gi.repository import GdkPixbuf, GLib, Gtk
    window = Gtk.Dialog(title='Lưu bản in thử từ iTaxViewer')
    window.add_button('Hủy', Gtk.ResponseType.CANCEL)
    save_button = window.add_button('Lưu PDF', Gtk.ResponseType.OK)
    save_button.set_sensitive(False)
    window.set_default_response(Gtk.ResponseType.CANCEL)
    box = window.get_content_area()
    box.set_spacing(5)
    box.set_border_width(8)
    box.add(Gtk.Label(label='Chọn bản và kiểm tra từng trang trước khi lưu vào ~/NOVIRA-PDF.\n'
                            'Bản sao dạng ảnh, không giữ chữ ký số hoặc lớp văn bản.'))
    version = Gtk.ComboBoxText()
    for i, pages in enumerate(pair, 1):
        version.append_text(f'Bản {i} · {len(pages)} trang')
    box.add(version)
    scroll = Gtk.ScrolledWindow()
    scroll.set_size_request(510, 272)
    preview = Gtk.Image()
    scroll.add(preview)
    box.pack_start(scroll, True, True, 0)
    bar = Gtk.Box(spacing=6)
    back, page, ahead = Gtk.Button(label='Trang trước'), Gtk.Label(), Gtk.Button(label='Trang sau')
    zoom = Gtk.ToggleButton(label='Phóng to')
    for widget in (back, page, ahead, zoom):
        bar.pack_start(widget, True, True, 0)
    box.add(bar)
    name = Gtk.Entry()
    name.set_text('mau.pdf')
    box.add(name)
    note = Gtk.Label()
    box.add(note)
    index = 0

    def show(at):
        nonlocal index
        selected = version.get_active()
        zoom.set_sensitive(selected >= 0)
        if selected < 0:
            back.set_sensitive(False)
            ahead.set_sensitive(False)
            page.set_text('Chọn bản in')
            return
        pages = pair[selected]
        index = max(0, min(at, len(pages) - 1))
        thumb = pages[index]
        if not zoom.get_active():
            thumb = thumb.copy()
            thumb.thumbnail((300, 260))
        w, h = thumb.size
        buf = GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(thumb.tobytes()),
                                            GdkPixbuf.Colorspace.RGB, False, 8, w, h, w * 3)
        preview.set_from_pixbuf(buf)
        for adjustment in (scroll.get_hadjustment(), scroll.get_vadjustment()):
            adjustment.set_value(0)
        zoom.set_label('Thu nhỏ' if zoom.get_active() else 'Phóng to')
        page.set_text(f'{index+1} / {len(pages)}')
        back.set_sensitive(index > 0)
        ahead.set_sensitive(index + 1 < len(pages))
        save_button.set_sensitive(True)

    version.connect('changed', lambda _: show(0))
    zoom.connect('toggled', lambda _: show(index))
    back.connect('clicked', lambda _: show(index-1))
    ahead.connect('clicked', lambda _: show(index+1))
    try:
        show(0)
        window.show_all()
        while window.run() == Gtk.ResponseType.OK and version.get_active() >= 0:
            try:
                return save(home, name.get_text(), pair[version.get_active()])
            except ValueError as exc:
                note.set_text(str(exc))
            except OSError:
                note.set_text('Chưa lưu được. Kiểm tra quyền ghi và dung lượng trống.')
    finally:
        window.destroy()
