"""Local ArtCraft discovery only. Child names are never install or launch arguments."""
import unicodedata

from ..i18n import prefers_vietnamese

LAUNCHER = 'artcraft-launcher'
DESKTOP_ID = 'ai.storyteller.artcraft-launcher.desktop'
# The inherited picker combines media and visual design. Find apps has a
# dedicated graphics category. Both views use the same fixed list.
PICKER_CATEGORIES = {'office': 'office', 'media': 'graphics'}
ENTRIES = (
    ('office', 'WordCraft', 'Soạn thảo văn bản', 'Word processing', 'x-office-document'),
    ('office', 'GridCraft', 'Bảng tính', 'Spreadsheets', 'x-office-spreadsheet'),
    ('office', 'DeckCraft', 'Trình chiếu', 'Presentations', 'x-office-presentation'),
    ('office', 'PdfCraft', 'Đọc và sắp xếp tệp PDF', 'Read and organize PDFs', 'application-pdf'),
    ('graphics', 'PhotoCraft', 'Chỉnh sửa ảnh', 'Photo editing', 'image-x-generic'),
    ('graphics', 'VectorCraft', 'Vẽ đồ họa vector', 'Vector illustration', 'applications-graphics'),
)


def _fold(text):
    text = unicodedata.normalize('NFD', text.strip().casefold().replace('đ', 'd'))
    return ''.join(c for c in text if not unicodedata.combining(c) and not c.isspace())


def matches(catalog, query, category):
    # Follow the validated, filtered catalog. Never recreate a hidden launcher.
    if LAUNCHER not in catalog.apps or not any(LAUNCHER in step.apps for step in catalog.steps):
        return []
    needle = _fold(query)
    return [entry for entry in ENTRIES
            if (not category or entry[0] == category)
            and any(needle in _fold(field) for field in (*entry[1:4], 'ArtCraft'))]


def activate(window):
    """Recheck installation at click time. Installing always needs a separate action."""
    if LAUNCHER in window.installed:
        window._launch(DESKTOP_ID)
    else:
        window.show_section('search')
        window.search_view.open_catalog_app(window.catalog.app(LAUNCHER))


def wordcraft_input_help(window):
    """Give reversible advice without changing the active input context."""
    from gi.repository import Adw
    vi = prefers_vietnamese()
    body = (
        'Trong WordCraft 0.21.0 trên X11, Lotus có thể hiện từ đang ghép dấu trong ô nhỏ. '
        'Thử gõ “ăn cơm ăn uống” trong tài liệu trống rồi nhấn cách. Kiểm tra đủ chữ và dấu trên dòng.\n\n'
        'Nên giữ chế độ Gạch chân (Preedit). Khi thử Uinput (Mượt) trên máy ảo, một số chữ bị lặp hoặc mất.\n\n'
        'Nếu đã đổi chế độ riêng, đặt con trỏ trên trang và nhấn phím dưới Esc. '
        'Chỉ chọn Chế độ gõ mặc định khi menu hiện “App: wordcraft” và trước đây bạn dùng mặc định. '
        'Nếu phím chỉ chèn ký tự, hãy xóa ký tự đó và kiểm tra phím tắt menu trong cài đặt Lotus.'
        if vi else
        'In WordCraft 0.21.0 on X11, Lotus may show the current word in a small box. '
        'Try typing “ăn cơm ăn uống” in a blank document and press Space. Check the text and accents.\n\n'
        'Keep Preedit enabled. In a virtual machine, Uinput (Smooth) duplicated or dropped letters.\n\n'
        'If you changed the mode for WordCraft, focus the document and press the grave key below Esc. '
        'Choose Default Typing only if the menu shows “App: wordcraft” and you previously used the default. '
        'If the key inserts a character, delete it and check the mode menu shortcut in Lotus settings.'
    )
    dialog = Adw.AlertDialog(heading='Gõ tiếng Việt trong WordCraft' if vi else 'Vietnamese input in WordCraft',
                             body=body)
    dialog.add_response('close', 'Đóng' if vi else 'Close')
    dialog.set_close_response('close')
    dialog.present(window)


def _row(view, entry):
    from gi.repository import Adw, Gtk
    _, name, vi, en, icon = entry
    vietnamese = prefers_vietnamese()
    row = Adw.ActionRow(title=name, subtitle=vi if vietnamese else en, use_markup=False)
    row.add_prefix(Gtk.Image.new_from_icon_name(icon))
    if name == 'WordCraft':
        help_button = Gtk.Button(icon_name='help-about-symbolic', valign=Gtk.Align.CENTER)
        help_button.set_tooltip_text('Gõ tiếng Việt trong WordCraft' if vietnamese else 'Vietnamese input in WordCraft')
        help_button.connect('clicked', lambda _button: wordcraft_input_help(view.get_root()))
        row.add_suffix(help_button)
    button = Gtk.Button(label='ArtCraft Launcher', valign=Gtk.Align.CENTER)
    button.set_tooltip_text(
        f'Mở ArtCraft Launcher rồi chọn {name}. Nếu chưa cài Launcher, xem trang cài đặt.'
        if vietnamese else
        f'Open ArtCraft Launcher and select {name}. If needed, review the launcher installation page.')
    button.connect('clicked', lambda _button: activate(view.get_root()))
    row.add_suffix(button)
    row.set_activatable_widget(button)
    return row


def picker_rows(view, step):
    category = PICKER_CATEGORIES.get(step)
    if category:
        for entry in matches(view.catalog, '', category):
            yield _row(view, entry)


def search_group(view, query, category):
    entries = matches(view.catalog, query, category)
    if not entries:
        return None
    from gi.repository import Gtk
    group = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
    group.add_css_class('boxed-list')
    for entry in entries:
        group.append(_row(view, entry))
    return group
