"""Exercise the pinned App Center handlers without GTK, polkit, APT or downloads."""
import ast
import contextlib
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage_fonts as fonts

UPSTREAM = Path(__file__).resolve().parents[3] / 'packages/caramos-app-center'


def source(name):
    return (UPSTREAM / name).read_bytes().replace(b'\r\n', b'\n')


def handlers(name, *wanted, **objects):
    tree = ast.parse(fonts.transform(name, source(name)))
    selected = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in wanted]
    assert len(selected) == len(wanted)
    exec(compile(ast.Module(body=selected, type_ignores=[]), name, 'exec'), objects)
    return SimpleNamespace(**objects)


class FontPolicy(unittest.TestCase):
    def test_license_and_input_versions(self):
        self.assertEqual(sha256(fonts.OFL.read_bytes()).hexdigest(), fonts.OFL_PIN)
        for name in fonts.PINS:
            result = fonts.transform(name, source(name))
            self.assertEqual(result, fonts.transform(name, result))
            with self.assertRaises(ValueError):
                fonts.transform(name, result + b'\n')
        recipe = fonts.transform(fonts.RECIPE, source(fonts.RECIPE))
        self.assertLess(recipe.index(b'remove_packages'), recipe.index(b'NOVIRA_FONT_CONSENT'))
        self.assertLess(recipe.index(b'NOVIRA_FONT_CONSENT'), recipe.index(b'debconf-set-selections'))

    def test_dialog(self):
        for vi in (True, False):
            for response in ('cancel', 'accept'):
                dialog = Mock()
                runner = Mock()
                ui = handlers(fonts.UI, '_needs_font_consent', 'start', __package__='qa.ui',
                              HelperRun=runner, Adw=Mock(AlertDialog=Mock(return_value=dialog)), Gtk=Mock())
                view = Mock(helper_action='install', args=['ms-fonts'], apps=[])
                with patch.dict(sys.modules, {'qa.i18n': SimpleNamespace(prefers_vietnamese=lambda: vi)}):
                    ui.start(view)
                runner.assert_not_called()
                dialog.set_default_response.assert_called_once_with('cancel')
                dialog.set_close_response.assert_called_once_with('cancel')
                dialog.add_response.assert_any_call('cancel', 'Hủy' if vi else 'Cancel')
                dialog.connect.call_args.args[1](dialog, response)
                if response == 'accept':
                    self.assertEqual(runner.call_args.args[:2], ('install', ['ms-fonts', fonts.FLAG]))
                else:
                    view.on_cancelled.assert_called_once_with()
                    runner.assert_not_called()
                self.assertEqual(view.args, ['ms-fonts'])

    def test_helper(self):
        parse = Mock(side_effect=ValueError('stop before authorization'))
        api = handlers(fonts.HELPER, '_needs_font_consent', 'main', sys=sys, EXIT_USAGE=2,
                       helper_actions=SimpleNamespace(parse_request=parse), UsageError=ValueError)
        for args, needs in [
            (['install', 'ms-fonts'], True), (['recipe-reinstall', 'ms-fonts'], True),
            (['batch', 'install=other', 'install=ms-fonts'], True),
            (['batch', 'recipe-reinstall=ms-fonts'], True),
            (['remove', 'ms-fonts'], False), (['install', 'other'], False), ([], False),
        ]:
            for consent in (True, False):
                parse.reset_mock()
                with contextlib.redirect_stderr(StringIO()):
                    api.main(args + ([fonts.FLAG] if consent else []))
                if needs == consent:
                    parse.assert_called_once_with(args)
                else:
                    parse.assert_not_called()

    def test_recipe(self):
        stream = Mock(return_value=0)
        helper = handlers(fonts.HELPER, '_recipe', App=object, os=Mock(), _stream=stream, RECIPE_ENV={})
        instance = SimpleNamespace(recipe_dir=(UPSTREAM / fonts.RECIPE).parent)
        app = SimpleNamespace(recipe='ms-fonts')
        with self.assertRaisesRegex(RuntimeError, 'license'):
            helper._recipe(instance, app, 'install')
        stream.assert_not_called()
        instance._font_consent = True
        helper._recipe(instance, app, 'install')
        self.assertEqual(stream.call_args.kwargs['env'], {'NOVIRA_FONT_CONSENT': 'yes'})
        helper._recipe(instance, app, 'remove')
        self.assertEqual(stream.call_args.kwargs['env'], {})


if __name__ == '__main__':
    unittest.main()
