"""Preview-only XIM defaults, independent of the ISO and of the QA user's home."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import stage


class WordCraftDefaults(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.skel = self.root / 'etc/skel'
        self.conf = self.skel / '.config/fcitx5/conf'
        self.conf.mkdir(parents=True)
        self.lotus = self.conf / 'lotus.conf'
        self.original = (b'# CaramOS defaults for Lotus.\n# Values match the Lotus settings UI labels.\n'
                         b'InputMethod="Telex"\nMode="Preedit"\nOutputCharset="Unicode"\n'
                         b'ModeMenuKey="grave"\nShowModePreedit=True\n')
        self.lotus.write_bytes(self.original)

    def test_templates_only_and_repeatable(self):
        files = stage.wordcraft_defaults(self.root)
        self.assertEqual(set(files), {self.skel / '.xsessionrc', self.conf / 'xim.conf'})
        self.assertEqual(files[self.conf / 'xim.conf'], b'UseOnTheSpot=True\n')
        for path, data in files.items():
            path.write_bytes(data)
        self.assertEqual(stage.wordcraft_defaults(self.root), files)
        with self.assertRaises(ValueError):
            stage.verify_wordcraft(self.root)
        self.lotus.write_bytes(stage.plan_lotus_menu(self.original))
        stage.verify_wordcraft(self.root)
        (self.conf / 'xim.conf').unlink()
        with self.assertRaises(FileNotFoundError):
            stage.verify_wordcraft(self.root)
        self.assertFalse((self.root / 'home').exists())

    def test_refuse_foreign_defaults(self):
        for path in (self.conf / 'xim.conf', self.skel / '.xsessionrc', self.lotus):
            with self.subTest(file=path.name):
                path.write_bytes(b'custom\n')
                with self.assertRaises(ValueError):
                    stage.wordcraft_defaults(self.root)
                self.assertEqual(path.read_bytes(), b'custom\n')
                path.unlink()

    @unittest.skipUnless(os.name == 'posix', 'Linux Xsession')
    def test_reject_redirected_default(self):
        (self.skel / '.xsessionrc').symlink_to(self.root / 'missing')
        with self.assertRaises(ValueError):
            stage.wordcraft_defaults(self.root)

    @unittest.skipUnless(os.name == 'posix', 'Linux Xsession')
    def test_locale(self):
        script = self.skel / '.xsessionrc'
        script.write_bytes(stage.wordcraft_defaults(self.root)[script])
        def login(**env):
            return subprocess.check_output(
                ['/bin/sh', '-eu', '-c', '. "$1"; . "$1"; printf %s "${LANG:-}"', 'session', str(script)],
                env=env, text=True)
        self.assertEqual(login(LANG='vi_VN', XDG_SESSION_TYPE='x11'), 'vi_VN.UTF-8')
        for lang in ['en_US.UTF-8', 'vi_VN.UTF-8', 'C', 'ja_JP.UTF-8']:
            self.assertEqual(login(LANG=lang), lang)
        for override in [{'LC_ALL': 'C'}, {'LC_CTYPE': 'C'}, {'XDG_SESSION_TYPE': 'wayland'}]:
            self.assertEqual(login(LANG='vi_VN', **override), 'vi_VN')
        self.assertEqual(login(), '')
