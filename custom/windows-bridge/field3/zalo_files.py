"""Copy one explicitly selected file. Never mount a user's directory inside Wine."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import stat

MAX = 16 * 1024**2
EXT = ('.txt', '.pdf', '.png', '.jpg', '.jpeg', '.docx', '.xlsx')


def valid(name):
    return (isinstance(name, str) and name.isprintable() and name.strip() == name
            and len(name.encode('utf-8')) <= 160 and not name.startswith('.')
            and not any(c in name for c in '<>:"/\\|?*%')
            and name.lower().endswith(EXT)
            and name.split('.')[0].rstrip().upper() not in
            {'CON', 'PRN', 'AUX', 'NUL', *(f'{p}{i}' for p in ('LPT', 'COM') for i in range(10))})


@contextmanager
def directory(path, create=0):
    if path.anchor != '/' or '..' in path.parts:
        raise ValueError('Thư mục không hợp lệ.')
    flags = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
    fd = os.open('/', flags)
    try:
        for i, part in enumerate(path.parts[1:], 1):
            if i >= len(path.parts) - create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    pass
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        info = os.fstat(fd)
        if info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError('Cần thư mục thuộc tài khoản này và không cho người khác ghi.')
        yield fd
    finally:
        os.close(fd)


def prepare(prefix):
    for name in ('Gui', 'Nhan'):
        with directory(prefix / 'drive_c/NOVIRA' / name, create=2):
            pass


def snapshot(folder, name):
    if not valid(name):
        raise ValueError('Tên hoặc loại tệp chưa được hỗ trợ.')
    with directory(folder) as src:
        info = os.stat(name, dir_fd=src, follow_symlinks=False)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid()
                or not 0 < info.st_size <= MAX):
            raise ValueError('Chọn tệp thường, không liên kết, dung lượng từ 1 byte đến 16 MiB.')
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=src)
        with os.fdopen(fd, 'rb') as stream:
            if not os.path.samestat(info, os.fstat(fd)):
                raise ValueError('Tệp đã thay đổi.')
            data = stream.read(MAX + 1)
            end = os.fstat(fd)
            if (len(data) != info.st_size or info.st_mtime_ns != end.st_mtime_ns
                    or info.st_ctime_ns != end.st_ctime_ns or end.st_nlink != 1):
                raise ValueError('Tệp đang thay đổi. Hãy chờ tải xong.')
            return data


def copy_one(prefix, home, external, name, sending, dialog):
    if not external.is_relative_to(home) or any(
            part.startswith('.') for part in external.relative_to(home).parts):
        raise ValueError('Chỉ chọn thư mục cá nhân cục bộ, không dùng thư mục ẩn.')
    box = prefix / 'drive_c/NOVIRA'
    source, dest = (external, box / 'Gui') if sending else (box / 'Nhan', external)
    data = snapshot(source, name)
    action = ('Cho Zalo và tiến trình con đọc bản sao trong C:\\NOVIRA\\Gui?\n'
              'Tệp còn trong môi trường Zalo đến khi bạn xóa. Bạn tự chọn gửi trong Zalo.'
              if sending else f'Lưu bản sao từ Zalo vào {dest}?\nTệp chưa được xác minh. Không tự mở.')
    if not dialog(f'{action}\n{name} · {len(data)} byte\nSHA-256 {hashlib.sha256(data).hexdigest()}', True):
        return False
    with directory(dest) as folder:
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=folder)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(fd)
    return True


def dropped_paths(uris):
    from urllib.parse import unquote, urlsplit
    if not uris or len(uris) > 20:
        raise ValueError('Chọn từ 1 đến 20 tệp.')
    paths = []
    for uri in uris:
        if not uri.isprintable():
            raise ValueError('Đường dẫn tệp không hợp lệ.')
        item = urlsplit(uri)
        if (item.scheme != 'file' or item.netloc or item.query or item.fragment
                or not item.path.startswith('/') or item.path.startswith('//')):
            raise ValueError('Chỉ thả tệp trên máy này.')
        path = Path(unquote(item.path, errors='strict'))
        if not path.as_posix().isprintable() or '..' in path.parts or not valid(path.name):
            raise ValueError('Tên hoặc loại tệp chưa được hỗ trợ.')
        paths.append(path)
    return paths


def import_files(prefix, home, paths, dialog):
    if not 1 <= len(paths) <= 20:
        raise ValueError('Chọn từ 1 đến 20 tệp.')
    copied = 0
    for path in paths:
        try:
            if copy_one(prefix, home, path.parent, path.name, True, dialog):
                copied += 1
            else:
                break
        except (OSError, ValueError) as exc:
            dialog('Bỏ qua tệp đã có, tệp quá lớn hoặc tệp không an toàn.'
                   if isinstance(exc, OSError) else str(exc))
    if copied:
        dialog(f'Đã chép {copied}/{len(paths)} tệp. Trong Zalo nhấn kẹp giấy, '
               'chọn C:\\NOVIRA\\Gui rồi chọn tệp để gửi.')
    return copied


def manage(Gtk, prefix, home, dialog):
    from gi.repository import Gdk
    prepare(prefix)
    box = Gtk.MessageDialog(text='Tệp Zalo')
    box.format_secondary_text('Thả tệp từ NOVIRA vào đây hoặc bấm Chọn tệp gửi.\n'
                             'Trong Zalo, chọn tệp ở C:\\NOVIRA\\Gui.\n'
                             'Để lấy tệp về, lưu vào C:\\NOVIRA\\Nhan rồi bấm Lấy tệp nhận.\n'
                             'Tối đa 20 tệp, mỗi tệp 16 MiB. ' + ', '.join(EXT))
    box.add_button('Đóng', 0)
    box.add_button('Chọn tệp gửi…', 2)
    box.add_button('Lấy tệp nhận…', 3)
    dropped = []

    def receive(widget, context, x, y, data, info, timestamp):
        uris = data.get_uris() or []
        Gtk.drag_finish(context, bool(uris), False, timestamp)
        if uris:
            dropped.extend(uris)
            box.response(4)

    box.drag_dest_set(Gtk.DestDefaults.MOTION | Gtk.DestDefaults.HIGHLIGHT,
                      [Gtk.TargetEntry.new('text/uri-list', 0, 1)], Gdk.DragAction.COPY)

    def drop(widget, context, x, y, timestamp):
        target = widget.drag_dest_find_target(context, None)
        if not target:
            return False
        widget.drag_get_data(context, target, timestamp)
        return True

    box.connect('drag-drop', drop)
    box.connect('drag-data-received', receive)
    action = box.run()
    box.destroy()
    if action not in (2, 3, 4):
        return
    try:
        if action == 4:
            return import_files(prefix, home, dropped_paths(dropped), dialog)
        sending = action == 2
        if not sending:
            with directory(prefix / 'drive_c/NOVIRA/Nhan') as fd:
                names = []
                with os.scandir(fd) as files:
                    for i, entry in enumerate(files):
                        if i >= 1000:
                            raise ValueError('Quá nhiều tệp trong Nhan.')
                        if valid(entry.name) and entry.is_file(follow_symlinks=False):
                            names.append(entry.name)
            if not names:
                dialog('Chưa có tệp phù hợp. Hãy lưu tệp trong Zalo vào C:\\NOVIRA\\Nhan.')
                return
            choose = Gtk.Dialog(title='Chọn tệp nhận')
            choose.add_button('Hủy', 0)
            choose.add_button('Chọn nơi lưu…', 1)
            combo = Gtk.ComboBoxText()
            for item in sorted(names):
                combo.append_text(item)
            choose.get_content_area().add(combo)
            choose.show_all()
            combo.set_active(0)
            name = combo.get_active_text() if choose.run() == 1 else None
            choose.destroy()
            if not name:
                return
        picker = Gtk.FileChooserDialog(title='Chọn tệp gửi' if sending else 'Chọn thư mục lưu',
                    action=Gtk.FileChooserAction.OPEN if sending else Gtk.FileChooserAction.SELECT_FOLDER)
        picker.set_local_only(True)
        picker.add_button('Hủy', 0)
        picker.add_button('Chọn', 1)
        picker.set_select_multiple(sending)
        selected = picker.get_filenames() if picker.run() == 1 else []
        picker.destroy()
        if selected:
            if sending:
                return import_files(prefix, home, list(map(Path, selected)), dialog)
            if copy_one(prefix, home, Path(selected[0]), name, False, dialog):
                dialog('Đã lưu bản sao. Không tự mở tệp.')
    except FileExistsError:
        dialog('Đích đã tồn tại. Giữ nguyên tệp cũ. Hãy chọn tên hoặc thư mục khác.')
    except OSError:
        dialog('Chép tệp chưa hoàn tất. Kiểm tra quyền, dung lượng và tệp đích trước khi thử lại.')
