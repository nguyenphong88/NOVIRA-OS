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
    """Use Lotus's focused-app menu. A change here would target App Center itself."""
    from gi.repository import Adw
    vi = prefers_vietnamese()
    body = (
        'Nếu chữ đang gõ hiện trong ô riêng, hãy thử trên tài liệu trống.\n\n'
        '1. Đặt con trỏ trong WordCraft, bật Lotus và nhấn phím \u0060 (dưới Esc trên bàn phím US).\n'
        '2. Chỉ khi tên ứng dụng đúng là WordCraft, ghi nhớ chế độ cũ rồi chọn Uinput (Smooth) nếu có.\n'
        '3. Thử gõ “ăn cơm”, sửa dấu và xóa chữ. Nếu mất hoặc lặp chữ, mở lại menu và chọn chế độ cũ. '
        'Chọn Default Typing nếu trước đây dùng mặc định.\n\n'
        'Không thay đổi quyền thiết bị. Cần kiểm tra riêng theo phiên bản WordCraft.'
        if vi else
        'If composing text appears in a separate box, try this in a blank document.\n\n'
        '1. In WordCraft, place the cursor in the document, enable Lotus and press the grave key (below Esc on a US keyboard).\n'
        '2. Only if the app shown is WordCraft, note the current mode and select Uinput (Smooth) if available.\n'
        '3. Type “ăn cơm”, change accents and delete text. If text is missing or doubled, reopen the menu '
        'and restore the previous mode. Choose Default Typing if you previously used the default.\n\n'
        'Keep device permissions unchanged. Results may vary by WordCraft version.'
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
