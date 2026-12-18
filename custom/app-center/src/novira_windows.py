"""Personal Windows applications. Only Bridge may manage their data or versions."""
from datetime import datetime
from threading import Thread

from gi.repository import Adw, GLib, Gtk

from ..i18n import prefers_vietnamese
from . import bridge_client
from .common import boxed_list, clamp, label, page_box, scrolled, secondary, themed_image


def tr(vi, en):
    return vi if prefers_vietnamese() else en


class WindowsApps(Adw.Bin):
    def __init__(self):
        super().__init__()
        self.loading = False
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
        except FileNotFoundError:
            GLib.idle_add(self._show, None, True)
        except Exception:
            # Do not leak paths, installer metadata or stderr in a GTK dialog.
            GLib.idle_add(self._show, None, False)
        else:
            GLib.idle_add(self._show, rows, False)

    def _show(self, rows, missing):
        self.loading = False
        self.button.set_sensitive(True)
        if rows is None:
            title = tr('Cần phiên bản Bridge hỗ trợ danh sách ứng dụng',
                       'A compatible version of Bridge is required') if missing else tr(
                           'Không đọc được danh sách ứng dụng', 'Could not read the app list')
            self.view.set_content(Adw.StatusPage(icon_name='dialog-warning-symbolic', title=title,
                description=tr('Kiểm tra NOVIRA Bridge rồi chọn Làm mới.',
                               'Check NOVIRA Bridge and refresh the list.')))
        elif not rows:
            self.view.set_content(Adw.StatusPage(icon_name='application-x-executable-symbolic',
                title=tr('Chưa có ứng dụng Windows', 'No Windows apps yet'),
                description=tr('Mở tệp EXE hoặc MSI bằng NOVIRA Bridge để cài ứng dụng.',
                               'Open an EXE or MSI with NOVIRA Bridge to install an app.')))
        else:
            body = page_box()
            summary = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            summary.append(label(tr('Đã cài qua NOVIRA Bridge', 'Installed with NOVIRA Bridge'), 'title-2'))
            summary.append(secondary(tr('Bản thử này chỉ hiển thị ứng dụng của bạn. Chưa thể cập nhật tại đây.',
                                        'This preview lists your apps. Updates are not yet available here.')))
            body.append(summary)
            listing = boxed_list()
            for item in rows:
                listing.append(self._row(item))
            body.append(listing)
            self.view.set_content(scrolled(clamp(body)))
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
