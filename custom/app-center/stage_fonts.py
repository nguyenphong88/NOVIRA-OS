"""Offline Preview 9 font policy. No package download or license acceptance at build time."""
from hashlib import sha256
from pathlib import Path
import sys
import tempfile

BASE = 'usr/lib/python3/dist-packages/caramos_app_center/'
UI = BASE + 'ui/install.py'
HELPER = BASE + 'helper.py'
RECIPE = 'usr/share/caramos-app-center/recipes/ms-fonts'
PINS = {
    UI: '488bb393ad05acee2cff940208bcbc9031c52971a64f041589e2af6912b08f07',
    HELPER: '32b1486f1fba117b42c76afa62f99e9e86135f4a35eeb934cb2ad0cab58e4a63',
    RECIPE: '623000e3b930dc4fc687f2432035f38189484d58f57ce3101239129ea4d2e510',
}
OFL = Path(__file__).with_name('BeVietnamPro-OFL.txt')
OFL_PIN = '6b7f8f73609a25ea78c891e34cf37b06f8a676b7ea986e941e43b009110f2a85'
FONT_PIN = 'c784ea397471fc19b5d3861b3bb86ad65f799c2eb6108f97593bd35f1a0594a9'
FLAG = '--accept-mscorefonts-eula'
CONSENT = """
def _needs_font_consent(action, args):
    if action == 'batch':
        return any(a in ('install=ms-fonts', 'recipe-reinstall=ms-fonts') for a in args)
    return action in ('install', 'recipe-reinstall') and 'ms-fonts' in args

"""
DIALOG = """        if not _needs_font_consent(self.helper_action, self.args):
            self.run = HelperRun(self.helper_action, self.args, self._on_event, self._on_exit)
            return
        from ..i18n import prefers_vietnamese
        vi = prefers_vietnamese()
        dialog = Adw.AlertDialog(heading='Microsoft Core Fonts', body=(
            'Hãy đọc điều khoản của Microsoft trước khi tải phông. Hủy sẽ dừng cả lượt cài đặt này.'
            if vi else 'Read the Microsoft license before downloading the fonts. Cancel stops this entire installation.'))
        dialog.set_extra_child(Gtk.LinkButton.new_with_label(
            'https://corefonts.sourceforge.net/eula.htm',
            'Đọc thỏa thuận cấp phép (EULA)' if vi else 'Read the license agreement (EULA)'))
        dialog.add_response('cancel', 'Hủy' if vi else 'Cancel')
        dialog.add_response('accept', 'Tôi đồng ý và cài đặt' if vi else 'I agree and install')
        dialog.set_default_response('cancel')
        dialog.set_close_response('cancel')

        def answer(_dialog, response):
            if response != 'accept':
                self.on_cancelled()
                return
            self.run = HelperRun(self.helper_action, [*self.args, '@FLAG@'], self._on_event, self._on_exit)

        dialog.connect('response', answer)
        dialog.present(self.get_root())""".replace('@FLAG@', FLAG)
VALIDATE = """    font_consent = bool(argv and argv[-1] == '@FLAG@')
    if font_consent:
        argv = argv[:-1]
    if font_consent != bool(argv and _needs_font_consent(argv[0], argv[1:])):
        print('Microsoft Core Fonts require explicit consent for this request.', file=sys.stderr)
        return EXIT_USAGE
""".replace('@FLAG@', FLAG)
ENV = """        env = dict(RECIPE_ENV)
        if app.recipe == 'ms-fonts' and action == 'install':
            if not getattr(self, '_font_consent', False):
                raise RuntimeError('Microsoft Core Fonts license was not accepted')
            env['NOVIRA_FONT_CONSENT'] = 'yes'
        code = _stream([str(recipe), action], on_line, env=env)"""
GATE = """if [[ ${NOVIRA_FONT_CONSENT:-} != yes ]]; then
    echo 'Microsoft Core Fonts require explicit license acceptance.' >&2
    exit 1
fi

"""


def edits(name):
    if name == RECIPE:
        question = 'echo "ttf-mscorefonts-installer msttcorefonts/accepted-mscorefonts-eula'
        return [('CaramOS accepts it here for the user who chose the fonts.',
                 'only relay the answer from this installation dialog.'),
                (question, GATE + question)]
    if name == UI:
        return [('class InstallView(Adw.Bin):', CONSENT + 'class InstallView(Adw.Bin):'),
                ('        self.run = HelperRun(self.helper_action, self.args, self._on_event, self._on_exit)', DIALOG)]
    main = 'def main(argv: list[str] | None = None) -> int:'
    parse = '    try:\n        request = helper_actions.parse_request(argv)'
    return [(main, CONSENT + main), (parse, VALIDATE + parse),
            ('        return Helper(catalog).dispatch(request)',
             '        helper = Helper(catalog)\n        helper._font_consent = font_consent\n        return helper.dispatch(request)'),
            ('        code = _stream([str(recipe), action], on_line, env=dict(RECIPE_ENV))', ENV)]


def transform(name, data):
    pairs = edits(name)
    source = data.decode()
    for old, new in reversed(pairs):
        source = source.replace(new, old, 1)
    if sha256(source.encode()).hexdigest() != PINS[name]:
        raise ValueError('Review App Center ' + name)
    original = source
    for old, new in pairs:
        if source.count(old) != 1:
            raise ValueError('Unknown font handler ' + name)
        source = source.replace(old, new)
    if data.decode() not in (original, source):
        raise ValueError('Partial changes ' + name)
    if name != RECIPE:
        compile(source, name, 'exec')
    return source.encode()


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline image required')
    folder = root / 'usr/share/fonts/truetype/be-vietnam-pro'
    if folder.resolve(strict=True) != folder:
        raise ValueError('Review font directory')
    fonts = list(folder.glob('*.ttf'))
    if any(p.is_symlink() or not p.is_file() for p in fonts):
        raise ValueError('Unexpected font input')
    sums = ''.join(sorted(sha256(p.read_bytes()).hexdigest() + '  ' + p.name + '\n' for p in fonts))
    notice = OFL.read_bytes()
    if sha256(sums.encode()).hexdigest() != FONT_PIN or sha256(notice).hexdigest() != OFL_PIN:
        raise ValueError('Review Be Vietnam Pro files and license')
    target = folder / 'OFL.txt'
    if target.is_symlink() or (target.exists() and target.read_bytes() != notice):
        raise ValueError('Unknown OFL notice')
    updates = {}
    for name in PINS:
        path = root / name
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError(name)
        data = path.read_bytes()
        result = transform(name, data)
        if data != result:
            updates[path] = result
    if not target.exists():
        updates[target] = notice
    for path, data in updates.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            out = Path(tmp) / path.name
            out.write_bytes(data)
            out.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
            out.replace(path)
    print('Updated font policy files:', len(updates))


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
