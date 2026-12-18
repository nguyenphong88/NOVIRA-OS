# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate the three update paths in Cinnamon Settings."""
from gi.repository import Gio, GLib, Gtk
from SettingsWidgets import SidePage
from xapp.GSettingsWidgets import SettingsPage, SettingsWidget


class Module:
    name = 'noviraupdates'
    category = 'admin'

    def __init__(self, content_box):
        self.vi = GLib.get_language_names()[0].startswith('vi')
        title = 'Cập nhật NOVIRA' if self.vi else 'NOVIRA Updates'
        self.comment = title
        self.sidePage = SidePage(title, 'software-update-available',
                                 'update,upgrade,ota,cập nhật', content_box, module=self)

    def on_module_selected(self):
        if self.loaded:
            return
        page = SettingsPage()
        targets = (
            ('NOVIRA', 'Kiểm tra phiên bản' if self.vi else 'Check versions', None),
            ('Linux Mint / Ubuntu', 'Cập nhật hệ thống' if self.vi else 'System updates',
             ['/usr/bin/mintupdate']),
            ('Kho ứng dụng' if self.vi else 'App Center',
             'Cập nhật ứng dụng' if self.vi else 'Application updates',
             ['/usr/bin/caramos-app-center', '--page', 'updates']))
        section = page.add_section('Nguồn cập nhật' if self.vi else 'Update sources')
        for name, label, command in targets:
            row = SettingsWidget()
            row.pack_start(Gtk.Label(label=name), False, False, 0)
            button = Gtk.Button(label=label)
            button.connect('clicked', self._launch, command)
            row.pack_end(button, False, False, 0)
            section.add_row(row)
        status = SettingsWidget()
        self.result = Gtk.Label(xalign=0, label=(
            'NOVIRA chỉ kiểm tra khi bạn yêu cầu. Bản thử chưa cài cập nhật NOVIRA.'
            if self.vi else 'NOVIRA checks only on request. This preview cannot apply NOVIRA updates.'))
        self.result.set_line_wrap(True)
        self.result.set_max_width_chars(58)
        status.pack_start(self.result, True, True, 0)
        section.add_row(status)
        self.sidePage.add_widget(page)

    def _launch(self, button, command):
        try:
            if command:
                Gio.Subprocess.new(command, Gio.SubprocessFlags.NONE)
                return
            button.set_sensitive(False)
            self.result.set_text('Đang kiểm tra…' if self.vi else 'Checking…')
            process = Gio.Subprocess.new(['/usr/bin/novira-update-check'],
                                         Gio.SubprocessFlags.STDOUT_PIPE)
            process.communicate_utf8_async(None, None, self._done, button)
        except GLib.Error:
            self.result.set_text('Không mở được trình cập nhật.' if self.vi else 'Cannot start the updater.')
            button.set_sensitive(True)

    def _done(self, process, result, button):
        message = ('Không xác minh được bản cập nhật NOVIRA.' if self.vi
                   else 'Could not verify NOVIRA updates.')
        try:
            ok, output, _ = process.communicate_utf8_finish(result)
            if ok and process.get_successful():
                message = output.strip() or ('Chưa có bản NOVIRA mới.' if self.vi else 'No NOVIRA updates.')
            elif process.get_if_exited() and process.get_exit_status() == 78:
                message = ('Chưa cấu hình kho NOVIRA. Bạn vẫn có thể cập nhật hệ thống và ứng dụng.'
                           if self.vi else 'NOVIRA archive not configured. System and app updates remain available.')
        except GLib.Error:
            pass
        button.set_sensitive(True)
        self.result.set_text(message)
