import os
from pathlib import Path
import subprocess
import shutil
import tempfile
import unittest
import stage


class InputSession(unittest.TestCase):
    def test_real_two_entries(self):
        source = Path(os.environ['CUSTOMOS_TEST_ROOTFS'])
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'usr/local/bin').mkdir(parents=True)
            folder = root/'etc/xdg/autostart'
            folder.mkdir(parents=True)
            for name in stage.PINS:
                shutil.copyfile(source/'etc/xdg/autostart'/name, folder/name)
            stage.stage(root)
            stage.stage(root)
            self.assertFalse((root/'home').exists())
            self.assertNotIn('X-Cinnamon', (folder/'caramos-fcitx5-lotus-enable.desktop').read_text())
            first = folder/'org.fcitx.Fcitx5.desktop'
            self.assertIn('Exec=/' + stage.WRAPPER, first.read_text())
            self.assertNotIn('--replace', first.read_text())
            first.write_text('unexpected')
            with self.assertRaises(ValueError):
                stage.stage(root)

    def test_preferences_and_duplicate_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            script = Path(__file__).with_name('novira-input-session').read_text()
            path = root/'fixture'
            path.write_text(script.replace('/usr/bin/fcitx5', '/bin/echo'))
            for program, body in [('id','echo "$UID_TEST"'), ('pgrep','exit "$LOOKUP"')]:
                f = root/program
                f.write_text('#!/bin/sh\n'+body+'\n')
                f.chmod(0o755)
            env = dict(PATH=d+':/usr/bin:/bin', HOME=d, GTK_IM_MODULE='fcitx',
                       XDG_SESSION_TYPE='x11', XMODIFIERS='@im=fcitx', LOOKUP='1', UID_TEST='1000')
            def launch(**changes):
                return subprocess.check_output(['/bin/sh',str(path)],env={**env,**changes},text=True).strip()
            self.assertEqual(launch(),'-d')
            for override in [dict(LOOKUP='0'),dict(UID_TEST='0'),dict(GTK_IM_MODULE='ibus'),
                             dict(XMODIFIERS='@im=ibus'),dict(XDG_SESSION_TYPE='wayland')]:
                self.assertEqual(launch(**override),'')
            pref = root/'.xinputrc'
            pref.write_text('run_im ibus\n')
            self.assertEqual(launch(),'')
            self.assertEqual(pref.read_text(),'run_im ibus\n')
            pref.write_text('run_im fcitx5\n')
            self.assertEqual(launch(),'-d')
