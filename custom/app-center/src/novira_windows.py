"""Personal Windows applications. Only Bridge may manage their data or versions."""
from datetime import datetime
import os
from threading import Thread

from gi.repository import Adw, GLib, Gtk

from ..i18n import prefers_vietnamese
from . import bridge_client, zalo_store
from .common import boxed_list, clamp, label, page_box, scrolled, secondary, themed_image


def tr(vi, en):
    return vi if prefers_vietnamese() else en


class WindowsApps(Adw.Bin):
    def __init__(self):
        super().__init__()
        self.loading = False
        self.action = None
        self.failed = False
        self.button = Gtk.Button(icon_name='view-refresh-symbolic',
                                 tooltip_text=tr('Làm mới danh sách', 'Refresh list'))
        self.button.connect('clicked', lambda *_: self.refresh())
        bar = Adw.HeaderBar()
        bar.pack_end(self.button)
        self.view = Adw.ToolbarView()
        self.view.add_top_bar(bar)
        self.set_child(self.view)

    def refresh(self):
        if self.loading:
            return
        self.loading = True
        self.button.set_sensitive(False)
        self.view.set_content(Adw.StatusPage(
            title=tr('Đang đọc danh sách ứng dụng…', 'Reading installed apps…'),
            child=Gtk.Spinner(spinning=True)))
        Thread(target=self._read, daemon=True).start()

    def _read(self):
        try:
            rows = bridge_client.inventory()
            folder = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
            state = zalo_store.status(rows, os.getuid(), folder)
        except FileNotFoundError:
            GLib.idle_add(self._show, None, True)
        except Exception:
            # Do not leak paths, installer metadata or stderr in a GTK dialog.
            GLib.idle_add(self._show, None, False)
        else:
            GLib.idle_add(self._show, rows, False, state)

    def _show(self, rows, missing, state=None):
        self.loading = False
        self.button.set_sensitive(True)
        if rows is None:
            title = tr('Cần phiên bản Bridge hỗ trợ danh sách ứng dụng',
                       'A compatible version of Bridge is required') if missing else tr(
                           'Không đọc được danh sách ứng dụng', 'Could not read the app list')
            self.view.set_content(Adw.StatusPage(icon_name='dialog-warning-symbolic', title=title,
                description=tr('Kiểm tra NOVIRA Bridge rồi chọn Làm mới.',
                               'Check NOVIRA Bridge and refresh the list.')))
        else:
            body = page_box()
            body.append(label(tr('Ứng dụng Windows', 'Windows apps'), 'title-2'))
            listing = boxed_list()
            listing.append(self._zalo(state))
            for item in rows:
                if item['install_id'] in zalo_store.identities(os.getuid()) and state != 'multiple':
                    continue
                listing.append(self._row(item))
            body.append(listing)
            body.append(secondary(tr('Các phiên bản được kiểm tra theo danh mục NOVIRA trên máy.',
                                     'Versions are checked against the local NOVIRA catalog.')))
            self.view.set_content(scrolled(clamp(body)))
        if getattr(self, 'pending', False):
            self.pending = False
            self.refresh()
        return GLib.SOURCE_REMOVE

    def _zalo(self, state):
        v = zalo_store.VERSION
        info = {
            'download': tr('Tải từ zalo.me · 214 MB', 'Download from zalo.me · 214 MB'),
            'install': tr('Đã tải và xác minh bộ cài', 'Installer downloaded and verified'),
            'installed': tr('Đã cài đặt', 'Installed'),
            'upgrade': tr('Đã cài 26.11.11 · Có bản mới ' + v + '. Chưa cho nâng cấp vì có bước gỡ bản cũ.',
                          'Installed 26.11.11 · New version ' + v + '. Upgrade blocked to protect existing data.'),
            'busy': tr('Đang dùng Bridge. Thoát Zalo bằng Ctrl+Q rồi làm mới.',
                       'Bridge is busy. Quit Zalo with Ctrl+Q and refresh.'),
            'missing': tr('Thiếu thư mục Tải xuống', 'Downloads folder unavailable'),
            'invalid': tr('Tệp trùng tên chưa được xác minh. Kiểm tra thư mục Tải xuống.',
                          'Unverified file with the same name. Check Downloads.'),
            'unknown': tr('Chưa xác minh được bản cài', 'Unverified installation'),
            'multiple': tr('Có nhiều hồ sơ. Kiểm tra trong Bridge.', 'Multiple profiles. Check Bridge.'),
        }[state]
        if state in ('download', 'install', 'installed'):
            info = v + ' · ' + info
        line = Gtk.Box(spacing=14, margin_top=12, margin_bottom=12, margin_start=16, margin_end=16)
        line.append(themed_image('internet-chat', 'mail-message-new-symbolic', size=36))
        details = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
        details.append(label('Zalo PC', 'heading'))
        details.append(secondary(info))
        if self.failed:
            details.append(secondary(tr('Không mở được trình tải hoặc Bridge.', 'Could not start downloader or Bridge.')))
        line.append(details)
        if self.action:
            line.append(Gtk.Spinner(spinning=True))
        elif state in zalo_store.COMMANDS:
            caption = tr('Tải về', 'Download') if state == 'download' else tr('Cài đặt', 'Install')
            button = Gtk.Button(label=caption, valign=Gtk.Align.CENTER)
            button.add_css_class('suggested-action')
            button.connect('clicked', self._start, state)
            line.append(button)
        return Gtk.ListBoxRow(child=line, activatable=False, selectable=False)

    def _start(self, button, action):
        if self.loading or self.action:
            return
        self.action = action
        self.failed = False
        button.set_sensitive(False)
        button.set_label(tr('Đang tải…', 'Downloading…') if action == 'download' else tr('Đang mở Bridge…', 'Opening Bridge…'))
        Thread(target=self._launch, args=(action,), daemon=True).start()

    def _launch(self, action):
        try:
            rows = bridge_client.inventory()
            folder = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
            if zalo_store.status(rows, os.getuid(), folder) == action:
                zalo_store.launch(action)
        except Exception:
            GLib.idle_add(self._finish, True)
        else:
            GLib.idle_add(self._finish, False)

    def _finish(self, failed):
        self.action = None
        self.failed = failed
        if self.loading:
            self.pending = True
        else:
            self.refresh()
        return GLib.SOURCE_REMOVE

    def _row(self, item):
        status = {
            'unknown': tr('Chưa xác minh được bản cập nhật', 'Update status unknown'),
            'unsupported': tr('Chưa hỗ trợ cập nhật', 'Updates not supported'),
            'busy': tr('Ứng dụng đang bận', 'App is busy'),
            'current': tr('Đang dùng bản mới nhất được hỗ trợ', 'Latest supported version'),
            'available': tr('Có bản mới', 'New version available'),
        }[item['state']]
        if item['state'] == 'available':
            status += ' · ' + item['target_version']
        version = item['installed_version'] or tr('Chưa rõ phiên bản', 'Version unknown')
        details = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
        name = item['name']
        if name == 'Ứng dụng Windows':
            name = tr(name, 'Windows application')
        details.append(label(name, 'heading', lines=2))
        details.append(secondary(version + '  ·  ' + status))
        stamp = item['checked_at']
        if stamp:
            local = datetime.fromisoformat(stamp.replace('Z', '+00:00')).astimezone()
            details.append(secondary(tr('Đã kiểm tra ', 'Checked ') + local.strftime('%x %H:%M'), 'caption'))
        # Distinguish parallel EXE and MSI installations without exposing a path.
        details.append(secondary(tr('Mã bản cài ', 'Installation ID ') + item['install_id'][:12], 'caption'))
        line = Gtk.Box(spacing=14, margin_top=12, margin_bottom=12, margin_start=16, margin_end=16)
        line.append(themed_image('application-x-executable', 'application-x-executable-symbolic', size=36))
        line.append(details)
        return Gtk.ListBoxRow(child=line, activatable=False, selectable=False)
