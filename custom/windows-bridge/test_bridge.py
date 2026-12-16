from pathlib import Path
import hashlib
import os
import stat
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import associations
import bridge


class Tests(unittest.TestCase):
    @unittest.skipUnless(os.name == 'posix', 'Linux advisory locks')
    def test_busy_prefix_does_not_start_another_server(self):
        with TemporaryDirectory() as temp, patch.object(bridge.subprocess, 'run') as run:
            first, other = Path(temp) / 'one', Path(temp) / 'two'
            first.mkdir()
            other.mkdir()
            args = bridge.maintenance_command(first, ':0', 'auth')
            with bridge.exclusive_prefix(first):
                with self.assertRaisesRegex(ValueError, 'đang được dùng'):
                    bridge.execute(args)
                run.assert_not_called()
                bridge.execute(bridge.maintenance_command(other, ':0', 'auth'))
                run.assert_called_once()
            run.side_effect = OSError('test')
            with self.assertRaises(OSError):
                bridge.execute(args)
            with bridge.exclusive_prefix(first):
                self.assertFalse(list(first.iterdir()))

    @unittest.skipUnless(os.name == 'posix', 'Linux seccomp')
    def test_filter_export(self):
        import tempfile
        with tempfile.TemporaryFile() as stream:
            bridge.shm_filter(stream)
            self.assertGreater(len(stream.read()), 8)

    def test_init_guards_partial_prefix(self):
        with TemporaryDirectory() as tmp, patch.object(bridge, 'execute') as run:
            root = Path(tmp).resolve()
            with self.assertRaises(ValueError):
                bridge.initialize(root, ':0', 'auth', None)
            self.assertEqual(run.call_args.args[0][-1], '--init')
            marker = root / 'user-data'
            marker.write_bytes(b'data')
            run.reset_mock()
            self.assertFalse(bridge.initialize(root, ':0', 'auth', lambda *_: False))
            run.assert_not_called()
            with self.assertRaises(ValueError):
                bridge.initialize(root, ':0', 'auth', lambda *_: True)
            self.assertEqual(run.call_args.args[0][-1], '--update')
            self.assertEqual(marker.read_bytes(), b'data')
            for arch in ('system32', 'syswow64'):
                self.assertFalse(bridge.ready(root))
                folder = root / 'drive_c/windows' / arch
                folder.mkdir(parents=True)
                for name in ('kernel32.dll', 'ntdll.dll', 'msiexec.exe'):
                    (folder / name).write_bytes(b'test')
            run.reset_mock()
            self.assertTrue(bridge.initialize(root, ':0', 'auth', None))
            run.assert_not_called()

    def test_maintenance_is_confined_to_selected_prefix(self):
        args = bridge.maintenance_command(Path('prefix'), ':0', 'auth')
        self.assertEqual(args[-2:], ['/usr/bin/wine', 'uninstaller'])
        self.assertEqual(args[args.index('--bind')+1:args.index('--bind')+3],
                         ['prefix', '/home/user/prefix'])
        self.assertIn('--unshare-all', args)
        self.assertNotIn('--share-net', args)

    def test_maintenance_rechecks_files_on_exit_one(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            prefix = home / ('a' * 64)
            exe = prefix / 'drive_c/Program Files/7-Zip/7zFM.exe'
            exe.parent.mkdir(parents=True)
            data = bytearray(512)
            data[:2] = b'MZ'
            data[60] = 128
            data[128:134] = b'PE\0\0L\x01'
            data[150] = 2
            exe.write_bytes(data)
            marker = prefix / 'keep.txt'
            marker.write_bytes(b'user')
            entry = bridge.shortcut(prefix, exe, home / '.local/share/applications')
            self.assertIsNone(bridge.stale_entry(prefix, entry))
            messages = []

            def uninstall(args):
                exe.unlink()
                raise bridge.subprocess.CalledProcessError(1, args)

            def decline(message, confirm=False):
                messages.append((message, confirm))
                return False

            with patch.object(bridge, 'execute', side_effect=uninstall):
                bridge.maintain(prefix, home, ':0', 'auth', decline)
            self.assertIn('mã 1', messages[0][0])
            self.assertIn('7zFM.exe', messages[0][0])
            self.assertTrue(messages[1][1])
            self.assertTrue(entry.exists())
            self.assertEqual(marker.read_bytes(), b'user')
            self.assertIsNone(bridge.stale_entry(home / ('b' * 64), entry))
            exe.write_bytes(data + b'new')
            self.assertIn('thay đổi', bridge.stale_entry(prefix, entry)[1])
            entry.write_bytes(b'# user edit\n' + entry.read_bytes())
            self.assertIsNone(bridge.stale_entry(prefix, entry))

    def test_manager_refresh_after_maintenance(self):
        with patch.object(bridge, 'manage_once', side_effect=[True, 0]) as once:
            self.assertEqual(bridge.manage(None, None, None, None, None, None), 0)
            self.assertEqual(once.call_count, 2)

    def test_private_label_is_stable(self):
        with TemporaryDirectory() as tmp:
            prefix = Path(tmp) / ('a' * 64)
            bridge.remember_name(prefix, 'bad\nname')
            bridge.remember_name(prefix, '/secret/name')
            self.assertFalse(prefix.with_suffix('.name').exists())
            bridge.remember_name(prefix, 'Bộ cài.exe')
            bridge.remember_name(prefix, 'other.exe')
            self.assertEqual(prefix.with_suffix('.name').read_text(encoding='utf-8'), 'Bộ cài.exe')

    @unittest.skipUnless(os.name == 'posix', 'Requires Linux mode bits')
    def test_inventory_skips_external_drive_and_open_prefix(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            uid = os.getuid()
            self.assertEqual(bridge.prefix_list(home, uid), [])
            a, b, c = [bridge.prepare_prefix(home, letter * 64, uid) for letter in 'abc']
            (a / 'drive_c').mkdir()
            (b / 'drive_c').symlink_to(home)
            (c / 'drive_c').mkdir()
            c.chmod(0o755)
            bridge.remember_name(a, 'setup.msi')
            self.assertEqual(bridge.prefix_list(home, uid), [(a.name, 'setup.msi')])

    def test_cancel_does_not_echo_command_or_paths(self):
        error = bridge.subprocess.CalledProcessError(66, ['/usr/bin/bwrap', '/home/qa/.Xauthority'])
        self.assertIn('66', bridge.error_message(error))
        for exc in (error, PermissionError(13, 'denied', '/home/qa/setup.exe')):
            for detail in ('/home/', 'bwrap', 'Xauthority', 'setup.exe'):
                self.assertNotIn(detail, bridge.error_message(exc))

    def test_runtime_uses_pinned_product_not_bootstrap_arch(self):
        for digest, target in bridge.VC14.items():
            with patch.object(bridge, 'snapshot', return_value=('EXE', 'x86', digest)):
                self.assertEqual(bridge.prepare_vc14(None, None), (target, digest))
        for result in (('MSI', '?', next(iter(bridge.VC14))), ('EXE', 'x64', 'a' * 64)):
            with patch.object(bridge, 'snapshot', return_value=result), self.assertRaises(ValueError):
                bridge.prepare_vc14(None, None)

    def test_known_launchers_only_and_no_execution(self):
        with TemporaryDirectory() as tmp, patch.object(bridge.subprocess, 'run', side_effect=AssertionError), \
                patch.object(bridge, 'desktop_dir', return_value=None):
            home = Path(tmp).resolve()
            prefix = home / ('a' * 64)
            drive = prefix / 'drive_c'
            data = bytearray(512)
            data[:2] = b'MZ'
            data[60] = 128
            data[128:134] = b'PE\0\0L\x01'
            data[150] = 2
            zalo = drive / 'users/test/AppData/Local/Programs/Zalo/Zalo.exe'
            zalo.parent.mkdir(parents=True)
            (zalo.parent / 'Uninstall.exe').write_bytes(data)
            zalo.write_bytes(b'invalid')
            self.assertIsNone(bridge.detected_launcher(prefix))
            zalo.write_bytes(data)
            self.assertEqual(bridge.detected_launcher(prefix), zalo)
            seven = drive / 'Program Files (x86)/7-Zip/7zFM.exe'
            seven.parent.mkdir(parents=True)
            seven.write_bytes(data)
            self.assertIsNone(bridge.detected_launcher(prefix))
            zalo.unlink()
            self.assertEqual(bridge.detected_launcher(prefix), seven)
            messages = []
            for _ in range(2):
                bridge.add_start_entry(prefix, seven, home, messages.append)
            self.assertIn('Không ghi đè', messages[-1])
            self.assertEqual(len(list(home.glob('.local/share/applications/*.desktop'))), 1)
            if os.name == 'posix':
                outside = home / 'outside.exe'
                seven.rename(outside)
                seven.symlink_to(outside)
                self.assertIsNone(bridge.detected_launcher(prefix))

    def test_installed_shortcut(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            prefix = root / ('a' * 64)
            target = prefix / 'drive_c/Program Files/Thử %f ; a.exe'
            target.parent.mkdir(parents=True)
            data = bytearray(512)
            data[:2] = b'MZ'
            data[60] = 128
            data[128:134] = b'PE\0\0L\x01'
            data[150] = 2
            target.write_bytes(data)
            folder = root / 'applications'
            result = bridge.shortcut(prefix, target, folder)
            content = result.read_text(encoding='utf-8')
            lines = [line for line in content.splitlines() if line.startswith('Exec=')]
            self.assertEqual(len(lines), 1)
            self.assertRegex(lines[0], r'^Exec=/usr/bin/novira-windows-bridge --installed [a-f0-9]{64} [a-f0-9]+ [a-f0-9]{64}$')
            _, _, key, encoded, digest = lines[0].split()
            self.assertEqual(key, prefix.name)
            args, name, arch = bridge.installed_command(prefix, encoded, digest, ':0', 'auth')
            self.assertEqual(name, 'Program Files/' + target.name)
            self.assertEqual(arch, 'x86')
            self.assertEqual(args[-4:], ['--chdir', '/home/user/prefix/drive_c/Program Files',
                                         '/usr/bin/wine', '/home/user/prefix/drive_c/' + name])
            self.assertIn('--unshare-all', args)
            with self.assertRaises(FileExistsError):
                bridge.shortcut(prefix, target, folder)
            target.write_bytes(data + b'other')
            with self.assertRaises(ValueError):
                bridge.installed_command(prefix, encoded, digest, ':0', 'auth')
            outside = prefix / 'outside.exe'
            outside.write_bytes(data)
            with self.assertRaises(ValueError):
                bridge.shortcut(prefix, outside, folder)
            with self.assertRaises(ValueError):
                bridge.installed_command(prefix, b'../outside.exe'.hex(), digest, ':0', 'auth')

    def test_restore_rejects_malformed_backup_before_mutation(self):
        with TemporaryDirectory() as tmp, patch.object(associations, 'mime', return_value=associations.HANDLER) as mime:
            target = Path(tmp) / 'backup'
            target.write_text('{"application/x-msi":"--version"}')
            with self.assertRaises(ValueError):
                associations.configure(target, False)
            self.assertTrue(target.exists())
            self.assertTrue(all(c.args[0] == 'query' for c in mime.call_args_list))

    def test_partial_install_rolls_back(self):
        defaults = dict.fromkeys(associations.TYPES, 'original.desktop')
        def mime(op, value, key):
            if op == 'query':
                return defaults[key]
            if key == associations.TYPES[2] and value == associations.HANDLER:
                raise OSError('Simulated desktop failure')
            defaults[key] = value
        with TemporaryDirectory() as tmp, patch.object(associations, 'mime', mime):
            target = Path(tmp) / 'backup'
            with self.assertRaises(OSError):
                associations.configure(target, True)
            self.assertEqual(set(defaults.values()), {'original.desktop'})
            self.assertFalse(target.exists())

    def test_snapshot(self):
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / 'sample.msi'
            staged = Path(tmp) / 'copy'
            data = bytes.fromhex('d0cf11e0a1b11ae1') + bytes(1048576) + b'end'
            src.write_bytes(data)
            # Windows lacks these Linux open flags. Only test copy semantics there.
            with patch.object(os, 'O_NOFOLLOW', getattr(os, 'O_NOFOLLOW', 0), create=True), \
                    patch.object(os, 'O_NONBLOCK', getattr(os, 'O_NONBLOCK', 0), create=True):
                result = bridge.snapshot(src, staged)
                src.write_bytes(b'changed')
                self.assertEqual(result, ('MSI', '?', hashlib.sha256(data).hexdigest()))
                self.assertEqual(staged.read_bytes(), data)
                with self.assertRaises(ValueError):
                    bridge.snapshot(src, Path(tmp) / 'another')

    def test_authority(self):
        home = Path.cwd().resolve()
        auth = home / '.Xauthority'
        for mode, uid in [(stat.S_IFREG | 0o644, 1000), (stat.S_IFREG | 0o600, 1001),
                          (stat.S_IFDIR | 0o700, 1000), (stat.S_IFLNK | 0o600, 1000)]:
            with patch.object(Path, 'lstat', return_value=SimpleNamespace(st_mode=mode, st_uid=uid)):
                with self.assertRaises(ValueError):
                    bridge.private_authority(home, auth, 1000)
        with self.assertRaises(ValueError):
            bridge.private_authority(home, home, 1000)
        with patch.object(Path, 'lstat', return_value=SimpleNamespace(st_mode=stat.S_IFREG | 0o600, st_uid=1000)):
            bridge.private_authority(home, auth, 1000)

    def test_private_prefix(self):
        home = Path.cwd().resolve()
        key = 'f' * 64
        target = home / '.local/share/novira/bridge' / key
        good = SimpleNamespace(st_uid=1000, st_mode=stat.S_IFDIR | 0o700)
        with patch.object(Path, 'mkdir', autospec=True) as mkdir, patch.object(Path, 'lstat', autospec=True) as info:
            with self.assertRaises(ValueError):
                bridge.prepare_prefix(home, '../escape', 1000)
            mkdir.assert_not_called()
            for mode, uid in [(stat.S_IFLNK | 0o700, 1000), (stat.S_IFDIR | 0o777, 1000),
                              (stat.S_IFDIR | 0o700, 1001)]:
                info.side_effect = lambda p: SimpleNamespace(st_mode=mode, st_uid=uid) if p == target.parent else good
                with self.assertRaises(ValueError):
                    bridge.prepare_prefix(home, key, 1000)
                self.assertNotIn(target, [c.args[0] for c in mkdir.call_args_list if c.args])
            info.side_effect = lambda p: SimpleNamespace(st_mode=stat.S_IFDIR | 0o755, st_uid=1000) if p == target else good
            with self.assertRaises(ValueError):
                bridge.prepare_prefix(home, key, 1000)
            info.side_effect = None
            info.return_value = good
            self.assertEqual(bridge.prepare_prefix(home, key, 1000), target)

    @unittest.skipUnless(os.name == 'posix', 'Requires Linux file types and permissions')
    def test_linux_paths(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            auth = home / '.Xauthority'
            auth.touch(mode=0o600)
            bridge.private_authority(home, auth, os.geteuid())
            link = home / 'link.exe'
            link.symlink_to(auth)
            with self.assertRaises(OSError):
                bridge.snapshot(link, home / 'payload')
            fifo = home / 'pipe.exe'
            os.mkfifo(fifo)
            with self.assertRaises(ValueError):
                bridge.snapshot(fifo, home / 'payload2')
            redirect = home / 'other'
            redirect.mkdir(mode=0o700)
            (home / '.local').symlink_to(redirect)
            with self.assertRaises(ValueError):
                bridge.prepare_prefix(home, 'f' * 64, os.geteuid())
            self.assertFalse((redirect / 'share').exists())

    def test_fcitx_xim_only_on_selected_session(self):
        for value in ('@im=fcitx', '', '@im=ibus', '@im=fcitx extra', None):
            env = {'DBUS_SESSION_BUS_ADDRESS': 'unrelated'}
            if value is not None:
                env['XMODIFIERS'] = value
            with patch.dict(os.environ, env, clear=True):
                args = bridge.runner(Path('prefix'), ':0', 'auth')
            self.assertIn('--clearenv', args)
            self.assertIn('--unshare-all', args)
            self.assertNotIn('DBUS_SESSION_BUS_ADDRESS', args)
            self.assertNotIn('unrelated', args)
            self.assertEqual('XMODIFIERS' in args, value == '@im=fcitx')
            if value == '@im=fcitx':
                i = args.index('XMODIFIERS')
                self.assertEqual(args[i-1:i+2], ['--setenv', 'XMODIFIERS', value])

    def test_fail_closed(self):
        for kind, display in [('BAT', ':0'), ('EXE', 'remote:1'), ('MSI', '')]:
            with self.assertRaises(ValueError):
                bridge.command(kind, 'prefix', 'file', display, 'auth')
        with patch.object(os, 'geteuid', return_value=0, create=True), \
                patch.object(bridge.sys, 'argv', ['bridge', 'sample.exe']), \
                patch.object(bridge.subprocess, 'run') as run:
            self.assertEqual(bridge.main(), 2)
            run.assert_not_called()

    def test_pe(self):
        for machine, arch in [(b'L\x01', 'x86'), (b'd\x86', 'x64')]:
            data = bytearray(512)
            data[:2] = b'MZ'
            data[60] = 128
            data[128:134] = b'PE\0\0' + machine
            data[150] = 2
            self.assertEqual(bridge.identify(Path('Tệp.EXE'), data), ('EXE', arch))
            data[151] = 32
            with self.assertRaises(ValueError):
                bridge.identify(Path('dll.exe'), data)

    def test_untrusted(self):
        for name in ('a.exe', 'a.msi', 'a.bat'):
            with self.assertRaises(ValueError):
                bridge.identify(Path(name), b'wrong')

    def test_msi(self):
        args = bridge.command('MSI', 'prefix', 'file; false', ':0', 'auth')
        self.assertEqual(args[-3:], ['msiexec', '/i', '/tmp/setup.msi'])
        self.assertIn('file; false', args)
        self.assertIn('--unshare-all', args)

    def test_restore(self):
        defaults = dict.fromkeys(associations.TYPES, 'original.desktop')
        def mime(op, value, key):
            if op == 'query':
                return defaults[key]
            defaults[key] = value
        with TemporaryDirectory() as tmp, patch.object(associations, 'mime', mime):
            target = Path(tmp) / 'backup'
            associations.configure(target, True)
            self.assertEqual(set(defaults.values()), {associations.HANDLER})
            defaults[associations.TYPES[0]] = 'changed.desktop'
            associations.configure(target, False)
            self.assertEqual(set(defaults.values()), {'original.desktop', 'changed.desktop'})
