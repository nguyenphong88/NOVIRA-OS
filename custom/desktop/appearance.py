#!/usr/bin/python3
"""Per-user theme choice and opt-in migration for the default Start instance."""
import json
import os
from pathlib import Path

MENU = {}
SCALING = ('scale-monitor-framebuffer', 'x11-randr-fractional-scaling')
FEATURES = 'experimental-features'


def scaling_plan(features, enabled):
    """Match Cinnamon Display's paired options, preserving unrelated flags and order."""
    if enabled:
        return [*features, *(flag for flag in SCALING if flag not in features)]
    return [flag for flag in features if flag not in SCALING]


def vietnamese(languages):
    """Match the active session's first message language, never a fallback."""
    return bool(languages) and languages[0].replace('-', '_').split('_')[0].split('.')[0].lower() == 'vi'


def labels(vi):
    if vi:
        return dict(title='Giao diện NOVIRA', mode='Chế độ màu', light='Sáng', dark='Tối',
                    current='Giao diện hiện tại', start='Bố cục Start', apply='Áp dụng hoặc khôi phục…',
                    error='Không thể đổi giao diện', close='Đóng',
                    scale='Tỷ lệ hiển thị', fractional='Cho phép tỷ lệ lẻ (thử nghiệm)',
                    text_scale='Chỉ đổi cỡ chữ', text_hint='Giữ tỷ lệ màn hình ở 100% để giảm tải đồ họa. Một số ứng dụng dùng cỡ chữ riêng.',
                    displays='Chọn tỷ lệ từng màn hình…',
                    hint='Chọn màn hình trong Bố cục rồi thử 125%, 150% hoặc 175% nếu có. '
                         'Tỷ lệ lẻ có thể làm mờ chữ hoặc tăng tải đồ họa.',
                    display_error='Không thể đổi tùy chọn. Hãy kiểm tra Cài đặt màn hình.',
                    keywords='giao diện, màu, sáng, tối, cá nhân hóa, Start, NOVIRA, tỷ lệ, màn hình, DPI')
    return dict(title='NOVIRA Appearance', mode='Color mode', light='Light', dark='Dark',
                current='Current theme', start='Start menu layout', apply='Apply or restore…',
                error='Cannot apply theme', close='Close',
                scale='Display scaling', fractional='Allow fractional scaling (experimental)',
                text_scale='Text size only', text_hint='Keep display scaling at 100% to reduce graphics load. Some apps use their own text size.',
                displays='Choose scale per display…',
                hint='Select a display in Layout and try 125%, 150% or 175% if available. '
                     'Fractional scaling can blur text or increase graphics load.',
                display_error='Could not change this option. Check Display settings.',
                keywords='appearance, color, light, dark, personalization, Start, NOVIRA, display, scaling, DPI')


def menu_plan(data, saved=None):
    if not MENU or (saved is not None and (not isinstance(saved, list) or not saved
                                            or len(set(saved)) != len(saved))):
        raise ValueError
    changes = {}
    for key in MENU if saved is None else saved:
        old, new = MENU[key]
        setting = data[key]
        value = setting['value']
        if (type(value) is not type(old) or type(setting['default']) is not type(new)
                or setting['default'] != new):
            raise ValueError
        if saved is not None:
            if value != new:
                raise ValueError
            changes[key] = old
        elif value == old:
            changes[key] = new
    return changes


def change_menu(Gio, GLib, Gtk, vi, parent=None):
    path = Path(GLib.get_user_config_dir()) / 'cinnamon/spices/Cinnamenu@json/0.json'
    backup = path.with_name('0.novira-restore')
    if (path.resolve(strict=True) != path or not path.is_file() or path.stat().st_uid != os.getuid()
            or path.stat().st_size > 1024**2 or backup.is_symlink()):
        raise ValueError
    file = Gio.File.new_for_path(str(path))
    _, content, tag = file.load_contents(None)
    data = json.loads(bytes(content))
    restore = backup.exists()
    if restore and (not backup.is_file() or backup.stat().st_uid != os.getuid() or backup.stat().st_size > 4096):
        raise ValueError
    changes = menu_plan(data, json.loads(backup.read_text()) if restore else None)
    if not changes:
        return 'Đã dùng bố cục mới hoặc tùy chọn riêng.' if vi else 'Already updated or customized.'
    title = (('Khôi phục Start' if vi else 'Restore Start') if restore else
             ('Áp dụng Start NOVIRA' if vi else 'Apply NOVIRA Start'))
    confirm = Gtk.MessageDialog(text=title, transient_for=parent, modal=True)
    confirm.add_button('Hủy' if vi else 'Cancel', Gtk.ResponseType.CANCEL)
    confirm.add_button(title, Gtk.ResponseType.OK)
    confirm.set_default_response(Gtk.ResponseType.CANCEL)
    confirm.format_secondary_text(
        (('Trở về các mặc định cũ, có thể bật lại tìm kiếm web.' if vi else
          'Restore old defaults. This may re-enable web search.') if restore else
         ('Chuyển các mặc định cũ sang danh sách, thanh ghim bên trái và tìm kiếm cục bộ. '
          'Giữ mục đã ghim. Mở lại đây để hoàn tác.' if vi else
          'Update old defaults to list view, left sidebar and local search. Keep pins. Return here to undo.')))
    result = confirm.run()
    confirm.destroy()
    if result != Gtk.ResponseType.OK:
        return None
    for key, value in changes.items():
        data[key]['value'] = value
    if not restore:
        with backup.open('x') as out:
            json.dump(list(changes), out)
    try:
        file.replace_contents(json.dumps(data, ensure_ascii=False, indent=4).encode(), tag, False,
                              Gio.FileCreateFlags.PRIVATE, None)
    except GLib.Error:
        if not restore:
            backup.unlink()
        raise
    if restore:
        backup.unlink()
    try:
        Gio.bus_get_sync(Gio.BusType.SESSION, None).call_sync(
            'org.Cinnamon', '/org/Cinnamon', 'org.Cinnamon', 'updateSetting',
            GLib.Variant('(ssss)', ('Cinnamenu@json', '0', next(iter(changes)), '')),
            None, Gio.DBusCallFlags.NONE, 5000, None)
    except GLib.Error:
        return ('Đã lưu. Nếu Start chưa đổi, hãy đăng xuất rồi đăng nhập lại.' if vi else
                'Saved. If Start still looks unchanged, sign out and back in.')
    return None


def settings_for(style, mode):
    variant = style[mode][0]
    return [('org.cinnamon.desktop.interface', 'gtk-theme', variant['gtk']),
            ('org.cinnamon.desktop.interface', 'icon-theme', variant['icons']),
            ('org.cinnamon.desktop.wm.preferences', 'theme', variant['gtk']),
            ('org.gnome.desktop.interface', 'color-scheme',
             'prefer-dark' if mode == 'dark' else 'default'),
            ('org.cinnamon.theme', 'name', variant['cinnamon'])]


def apply(settings, changes):
    pending = []
    for schema, key, value in changes:
        obj = settings(schema)
        if not obj.is_writable(key):
            raise RuntimeError(schema + '.' + key)
        pending.append((obj, key, value, obj.get_user_value(key)))
    done = []
    try:
        for obj, key, value, old in pending:
            if not obj.set_string(key, value):
                raise RuntimeError(key)
            done.append((obj, key, old))
    except Exception:
        for obj, key, old in reversed(done):
            if old is None:
                obj.reset(key)
            else:
                obj.set_value(key, old)
        raise


class Module:
    """Cinnamon Settings loads cs_*.py modules and owns the page lifecycle."""
    name = 'novira'
    category = 'appear'

    def __init__(self, content_box):
        from gi.repository import GLib
        from SettingsWidgets import SidePage
        self.vi = vietnamese(GLib.get_language_names())
        self.text = labels(self.vi)
        self.comment = ' · '.join(self.text[k] for k in ('mode', 'scale', 'start'))
        self.window = None
        self.sidePage = SidePage(self.text['title'], 'preferences-desktop-theme',
                                 self.text['keywords'], content_box, module=self)

    def _setParentRef(self, window):
        self.window = window

    def on_module_selected(self):
        if self.loaded:
            return
        from gi.repository import Gio, Gtk
        from xapp.GSettingsWidgets import SettingsPage, SettingsWidget

        page = SettingsPage()
        section = page.add_section(self.text['mode'])
        row = SettingsWidget()
        row.pack_start(Gtk.Label(label=self.text['current']), False, False, 0)
        current = Gtk.Label()
        self.theme = Gio.Settings.new('org.cinnamon.theme')
        self.theme.bind('name', current, 'label', Gio.SettingsBindFlags.GET)
        row.pack_end(current, False, False, 0)
        section.add_row(row)

        modes = SettingsWidget()
        for mode in ('light', 'dark'):
            button = Gtk.Button(label=self.text[mode])
            button.connect('clicked', self._set_theme, mode)
            modes.pack_start(button, True, True, 0)
        section.add_row(modes)

        section = page.add_section(self.text['scale'])
        schema = Gio.SettingsSchemaSource.get_default().lookup('org.novira.desktop', True)
        if schema:
            self.prefs = Gio.Settings.new('org.novira.desktop')
            row = SettingsWidget()
            row.pack_start(Gtk.Label(label='Chữ và thanh tác vụ' if self.vi else 'Text and taskbar'), False, False, 0)
            self.policy = Gtk.ComboBoxText()
            self.policy.append('auto', 'Tự động theo màn hình' if self.vi else 'Automatic by display')
            for ratio in ('100', '110', '125', '150'):
                self.policy.append(ratio, ratio + '%')
            self.policy.append('manual', 'Tùy chỉnh' if self.vi else 'Custom')
            self.policy.set_active_id(self.prefs.get_string('scale-mode'))
            row.pack_end(self.policy, False, False, 0)
            section.add_row(row)
        row = SettingsWidget()
        label = Gtk.Label(label=self.text['text_scale'], xalign=0)
        row.pack_start(label, False, False, 0)
        self.interface = Gio.Settings.new('org.cinnamon.desktop.interface')
        factor = Gtk.Adjustment(value=1, lower=0.5, upper=3, step_increment=0.05, page_increment=0.25)
        slider = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=factor)
        slider.set_digits(2)
        slider.set_size_request(205, -1)
        slider.connect('format-value', lambda _, value: f'{value:.0%}')
        for value in (1, 1.25, 1.5):
            slider.add_mark(value, Gtk.PositionType.BOTTOM, None)
        slider.get_accessible().set_name(self.text['text_scale'])
        self.interface.bind('text-scaling-factor', factor, 'value', Gio.SettingsBindFlags.DEFAULT)
        self.interface.bind_writable('text-scaling-factor', slider, 'sensitive', False)
        if schema:
            self.policy.connect('changed', self._select_scale)
            factor.connect('value-changed', self._manual_scale)
        row.pack_end(slider, False, False, 0)
        section.add_row(row)
        row = SettingsWidget()
        tip = Gtk.Label(label=self.text['text_hint'], xalign=0)
        tip.set_line_wrap(True)
        tip.set_max_width_chars(54)
        row.pack_start(tip, True, True, 0)
        section.add_row(row)
        row = SettingsWidget()
        row.pack_start(Gtk.Label(label=self.text['fractional']), False, False, 0)
        self.scaling = Gtk.Switch()
        self.scaling.set_valign(Gtk.Align.CENTER)
        row.pack_end(self.scaling, False, False, 0)
        section.add_row(row)
        self.muffin = Gio.Settings.new('org.cinnamon.muffin')
        self.muffin.connect('changed::' + FEATURES, self._sync_scaling)
        self.muffin.connect('writable-changed::' + FEATURES, self._sync_scaling)
        self._sync_scaling()
        self.scaling.connect('notify::active', self._toggle_scaling)
        row = SettingsWidget()
        hint = Gtk.Label(label=self.text['hint'], xalign=0)
        hint.set_line_wrap(True)
        hint.set_max_width_chars(40)
        row.pack_start(hint, True, True, 0)
        button = Gtk.Button(label=self.text['displays'])
        button.set_valign(Gtk.Align.CENTER)
        button.connect('clicked', self._open_display)
        row.pack_end(button, False, False, 0)
        section.add_row(row)

        if schema:
            section = page.add_section('Hiệu năng' if self.vi else 'Performance')
            row = SettingsWidget()
            hint = Gtk.Label(label=('Chế độ Nhẹ · Giảm hiệu ứng và giới hạn ảnh thu nhỏ trong Tệp'
                                   if self.vi else 'Lite mode · Reduce effects and limit file thumbnails'), xalign=0)
            hint.set_line_wrap(True)
            hint.set_max_width_chars(46)
            row.pack_start(hint, True, True, 0)
            lite = Gtk.Switch()
            lite.set_valign(Gtk.Align.CENTER)
            lite.set_active(bool(self.prefs.get_string('lite-restore')))
            lite.connect('notify::active', self._toggle_lite)
            row.pack_end(lite, False, False, 0)
            section.add_row(row)
        if MENU:
            section = page.add_section(self.text['start'])
            row = SettingsWidget()
            action = Gtk.Button(label=self.text['apply'])
            action.connect('clicked', self._update_menu)
            row.pack_end(action, False, False, 0)
            section.add_row(row)
        self.sidePage.add_widget(page)

    def _manual_scale(self, adjustment):
        if (not getattr(self, '_applying', False)
                and abs(adjustment.get_value() - self.prefs.get_double('last-scale')) > 0.001):
            self.policy.set_active_id('manual')

    def _select_scale(self, combo):
        import runpy
        from gi.repository import Gio, GLib
        if getattr(self, '_applying', False):
            return
        self._applying = True
        try:
            helper = runpy.run_path('/usr/lib/novira/display-policy')
            mode = combo.get_active_id()
            detected = helper['monitor_factor']() if mode == 'auto' else None
            helper['scale_display'](Gio.Settings.new, GLib.Variant, mode, detected)
            if mode == 'auto' and (detected is None or self.scaling.get_active()):
                self._notice('Giữ tỷ lệ hiện tại. Tự động cần một màn hình 100% có thông tin kích thước, tắt tỷ lệ lẻ.'
                             if self.vi else 'Scale unchanged. Auto needs one display at 100% with physical dimensions and fractional scaling off.')
        except (ValueError, OSError, GLib.Error, ImportError):
            combo.set_active_id(self.prefs.get_string('scale-mode'))
            self._notice(self.text['display_error'])
        finally:
            self._applying = False

    def _toggle_lite(self, switch, pspec):
        import runpy
        from gi.repository import Gio, GLib
        if switch.get_active() == bool(self.prefs.get_string('lite-restore')):
            return
        try:
            helper = runpy.run_path('/usr/lib/novira/display-policy')
            helper['lite_mode'](Gio.Settings.new, GLib.Variant, switch.get_active())
        except (OSError, ValueError, TypeError, GLib.Error):
            switch.set_active(bool(self.prefs.get_string('lite-restore')))
            self._notice('Không thể đổi chế độ hiệu năng.' if self.vi else 'Cannot change the performance mode.')

    def _sync_scaling(self, *args):
        self.scaling.set_sensitive(self.muffin.is_writable(FEATURES))
        self.scaling.set_active(set(SCALING).issubset(self.muffin.get_strv(FEATURES)))

    def _toggle_scaling(self, switch, pspec):
        from gi.repository import GLib
        features = self.muffin.get_strv(FEATURES)
        enabled = switch.get_active()
        if enabled == set(SCALING).issubset(features):
            return
        try:
            if self.muffin.is_writable(FEATURES) and self.muffin.set_strv(
                    FEATURES, scaling_plan(features, enabled)):
                return
        except GLib.Error:
            pass
        self._sync_scaling()
        self._notice(self.text['display_error'])

    def _open_display(self, button):
        import subprocess
        try:
            subprocess.Popen(['/usr/bin/cinnamon-settings', 'display'])
        except OSError:
            self._notice(self.text['display_error'])

    def _notice(self, message):
        from gi.repository import Gtk
        info = Gtk.MessageDialog(text=message, transient_for=self.window, modal=True)
        info.add_button(self.text['close'], Gtk.ResponseType.CLOSE)
        info.run()
        info.destroy()

    def _update_menu(self, button):
        from gi.repository import Gio, GLib, Gtk
        try:
            message = change_menu(Gio, GLib, Gtk, self.vi, self.window)
        except (OSError, ValueError, TypeError, KeyError, GLib.Error):
            message = ('Không thể đồng bộ Start. Kiểm tra cấu hình Cinnamenu và mở lại Giao diện.' if self.vi
                       else 'Unable to update Start. Check Cinnamenu settings and reopen Appearance.')
        if message:
            self._notice(message)

    def _set_theme(self, button, mode):
        from gi.repository import Gio, GLib
        try:
            source = Path('/usr/share/cinnamon/styles.d/40_novira.styles')
            style = json.loads(source.read_text(encoding='utf-8'))['styles'][0]
            apply(Gio.Settings.new, settings_for(style, mode))
        except (OSError, ValueError, TypeError, KeyError, IndexError, RuntimeError, GLib.Error):
            self._notice(self.text['error'])
        finally:
            Gio.Settings.sync()
