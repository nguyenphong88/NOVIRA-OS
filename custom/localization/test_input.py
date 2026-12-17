import os
from pathlib import Path
import subprocess
import shutil
import tempfile
import unittest
import stage


class InputSession(unittest.TestCase):
    def test_lotus_menu_key_list_for_r2_defaults_only(self):
        hook = Path(__file__).resolve().parents[2] / 'config/hooks/live/0150-fcitx5-lotus.hook.chroot'
        original = hook.read_text(encoding='utf-8').split("<<'LOTUSCONF'\n")[1].split("LOTUSCONF\n")[0].encode()
        updated = stage.plan_lotus_menu(original)
        self.assertEqual(updated, original.replace(b'ModeMenuKey="grave"\n', b'') + b'\n[ModeMenuKey]\n0=grave\n')
        self.assertEqual(stage.plan_lotus_menu(updated), updated)
        custom = original.replace(b'grave', b'F10')
        self.assertEqual(stage.plan_lotus_menu(custom), custom)

    def test_real_two_entries(self):
        source = Path(os.environ['CUSTOMOS_TEST_ROOTFS'])
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'usr/local/bin').mkdir(parents=True)
            folder = root/'etc/xdg/autostart'
            folder.mkdir(parents=True)
            for name in stage.PINS:
                shutil.copyfile(source/'etc/xdg/autostart'/name, folder/name)
            locale = root/'etc/locale.conf'
            locale.write_bytes(b'LANG=vi_VN.UTF-8\nLANGUAGE=vi_VN:vi\n')
            helper = root/'usr/share/applications/customos-installer.desktop'
            helper.parent.mkdir(parents=True)
            shutil.copyfile(Path(__file__).resolve().parents[1]/'installer/data'/helper.name, helper)
            stage.stage(root)
            self.assertEqual(locale.read_bytes(), b'LANG=vi_VN.UTF-8\n')
            locale.write_bytes(b'LANG=en_US.UTF-8\n')
            stage.stage(root)
            self.assertEqual(locale.read_bytes(), b'LANG=en_US.UTF-8\n')
            self.assertEqual(helper.read_text().count('NoDisplay=true'), 1)
            self.assertNotIn('CustomOS', helper.read_text())
            self.assertFalse((root/'home').exists())
            self.assertNotIn('X-Cinnamon', (folder/'caramos-fcitx5-lotus-enable.desktop').read_text())
            self.assertIn('Exec=/' + stage.WRAPPER + ' --vendor', (folder/stage.VENDOR).read_text())
            first = folder/'org.fcitx.Fcitx5.desktop'
            self.assertIn('Exec=/' + stage.WRAPPER, first.read_text())
            self.assertNotIn('--replace', first.read_text())
            wrapper = root/stage.WRAPPER
            wrapper.write_text('foreign')
            with self.assertRaises(ValueError):
                stage.stage(root)
            wrapper.unlink()
            first.write_text('unexpected')
            with self.assertRaises(ValueError):
                stage.stage(root)

    def test_vendor_session_guard(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'fixture'
            script = Path(__file__).with_name('novira-input-session').read_text()
            path.write_text(script.replace('$(id -u)', '1000').replace(
                '/usr/local/bin/caramos-fcitx5-lotus-enable', '/bin/echo vendor'))
            for desktop, session, expected in [('X-Cinnamon', '', ''), ('GNOME:X-Cinnamon', '', ''),
                                               ('', 'cinnamon', ''), ('MATE', 'mate', 'vendor')]:
                output = subprocess.check_output(['/bin/sh', str(path), '--vendor'], text=True,
                    env=dict(XDG_CURRENT_DESKTOP=desktop, GDMSESSION=session))
                self.assertEqual(output.strip(), expected)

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
            probe = root/'busctl'
            probe.write_text('#!/bin/sh\necho poll >> "$HOME/events"\n'
                             'case "$READY" in true) echo "i 2";; '
                             'timeout) exit 1;; *) echo "i 1";; esac\n')
            probe.chmod(0o755)
            sleep = root/'sleep'
            sleep.write_text('#!/bin/sh\nexit 0\n')
            sleep.chmod(0o755)
            def cinnamon(ready, lookup='1'):
                events = root/'events'
                events.write_text('')
                output = launch(XDG_CURRENT_DESKTOP='X-Cinnamon', READY=ready, LOOKUP=lookup)
                return output, len(events.read_text().splitlines())
            self.assertEqual(cinnamon('true'), ('-d', 1))
            self.assertEqual(cinnamon('true', '0'), ('', 1))
            self.assertEqual(cinnamon('false'), ('-d', 40))
            self.assertEqual(cinnamon('timeout'), ('-d', 40))
            for override in [dict(LOOKUP='0'),dict(UID_TEST='0'),dict(GTK_IM_MODULE='ibus'),
                             dict(XMODIFIERS='@im=ibus'),dict(XDG_SESSION_TYPE='wayland')]:
                self.assertEqual(launch(**override),'')
            pref = root/'.xinputrc'
            pref.write_text('run_im ibus\n')
            self.assertEqual(launch(),'')
            self.assertEqual(pref.read_text(),'run_im ibus\n')
            pref.write_text('run_im fcitx5\n')
            self.assertEqual(launch(),'-d')
