import importlib.util
import os
from pathlib import Path
import socket
import stat
import tempfile
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('launcher', Path(__file__).parents[1] / 'src/launcher.py')
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.live_patch = patch.object(launcher, 'require_live_session')
        self.live_patch.start()
        self.addCleanup(self.live_patch.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.uid = os.getuid()
        self.home = self.base / 'home'
        self.home.mkdir()
        self.cookie = self.home / '.Xauthority'
        self.cookie.write_bytes(b'test-only-auth-data')
        self.cookie.chmod(0o600)
        self.runtime_base = self.base / 'run'
        self.runtime = self.runtime_base / str(self.uid)
        self.runtime.mkdir(parents=True, mode=0o700)
        self.bus = socket.socket(socket.AF_UNIX)
        self.bus.bind(str(self.runtime / 'bus'))
        self.env = {'DISPLAY': ':0', 'XDG_RUNTIME_DIR': str(self.runtime),
                    'DBUS_SESSION_BUS_ADDRESS': f'unix:path={self.runtime}/bus'}

    def tearDown(self):
        self.bus.close()
        self.tmp.cleanup()

    def validate(self, env=None, uid=None):
        return launcher.session_environment(self.env if env is None else env,
                                            self.uid if uid is None else uid,
                                            str(self.home), str(self.runtime_base))

    def test_lightdm_cookie_fallback_and_clean_environment(self):
        env = dict(self.env, PYTHONPATH='/evil', LD_PRELOAD='/evil',
                   GTK_MODULES='/evil', GI_TYPELIB_PATH='/evil',
                   XDG_DATA_DIRS='/evil', LANG='vi_VN.UTF-8')
        clean = self.validate(env)
        self.assertEqual(clean['XAUTHORITY'], str(self.cookie))
        self.assertEqual(clean['HOME'], str(self.home))
        self.assertEqual(clean['LANG'], 'vi_VN.UTF-8')
        self.assertEqual(clean['XDG_DATA_DIRS'], '/usr/local/share:/usr/share')
        for key in ('PYTHONPATH', 'LD_PRELOAD', 'GTK_MODULES', 'GI_TYPELIB_PATH'):
            self.assertNotIn(key, clean)

    def test_explicit_cookie_preserved_and_wrong_cookie_not_fallback(self):
        self.assertEqual(self.validate(dict(self.env, XAUTHORITY=str(self.cookie)))['XAUTHORITY'], str(self.cookie))
        with self.assertRaises(launcher.SessionError):
            self.validate(dict(self.env, XAUTHORITY='/does-not-exist'))

    def test_missing_display_rejected_before_privileged_execution(self):
        runner = Mock()
        def validator(env, uid, home):
            return launcher.session_environment(env, self.uid, home, str(self.runtime_base))
        with self.assertRaises(launcher.SessionError):
            launcher.launch_user({}, 1000, str(self.home), runner, validator)
        runner.assert_not_called()

    def test_valid_user_launch_has_fixed_command_and_sanitized_environment(self):
        runner = Mock(return_value=Mock(returncode=0))
        def validator(env, uid, home):
            return launcher.session_environment(env, self.uid, home, str(self.runtime_base))
        with patch.object(launcher, 'trusted_file'):
            launcher.launch_user(dict(self.env, PYTHONPATH='/evil'), 1000,
                                 str(self.home), runner, validator)
        self.assertEqual(runner.call_args.args[0],
                         ['/usr/bin/sudo', '--non-interactive', '--', launcher.ROOT_LAUNCHER])
        self.assertNotIn('PYTHONPATH', runner.call_args.kwargs['env'])
        self.assertEqual(runner.call_args.kwargs['env']['XAUTHORITY'], str(self.cookie))

    def test_remote_display_rejected(self):
        for display in ('', 'host:0', 'localhost:10.0', ':0;reboot', ':0\n'):
            with self.subTest(display=display), self.assertRaises(launcher.SessionError):
                self.validate(dict(self.env, DISPLAY=display))

    def test_authority_symlink_rejected(self):
        link = self.home / 'link'
        link.symlink_to(self.cookie)
        with self.assertRaises(launcher.SessionError):
            self.validate(dict(self.env, XAUTHORITY=str(link)))

    def test_authority_wrong_owner_world_readable_directory_rejected(self):
        with self.assertRaises(launcher.SessionError):
            launcher.authority_file(self.cookie, self.uid + 1)
        self.cookie.chmod(0o644)
        with self.assertRaises(launcher.SessionError):
            self.validate()
        with self.assertRaises(launcher.SessionError):
            launcher.authority_file(self.home, self.uid)

    def test_foreign_bus_or_unsafe_runtime_rejected(self):
        with self.assertRaises(launcher.SessionError):
            self.validate(dict(self.env, DBUS_SESSION_BUS_ADDRESS='tcp:host=example.org'))
        self.runtime.chmod(0o755)
        with self.assertRaises(launcher.SessionError):
            self.validate()

    def test_invalid_root_identity_never_executes(self):
        with patch.object(launcher.os, 'getuid', return_value=0), \
             patch.object(launcher.os, 'geteuid', return_value=0), \
             patch.object(launcher.sys, 'argv', [launcher.ROOT_LAUNCHER]), \
             patch.object(launcher.os, 'execve') as execute:
            for env in ({}, {'SUDO_UID': '0'}, {'SUDO_UID': '-1'}):
                with self.assertRaises(launcher.SessionError):
                    launcher.launch_root(env)
            execute.assert_not_called()

    def test_extra_root_arguments_rejected(self):
        with patch.object(launcher.os, 'getuid', return_value=0), \
             patch.object(launcher.os, 'geteuid', return_value=0), \
             patch.object(launcher.sys, 'argv', [launcher.ROOT_LAUNCHER, '/evil']), \
             patch.object(launcher.os, 'execve') as execute:
            with self.assertRaises(launcher.SessionError):
                launcher.launch_root({})
            execute.assert_not_called()

    def test_failed_gdk_probe_never_executes_installer(self):
        import pwd
        user = pwd.getpwuid(self.uid)
        env = dict(self.env, SUDO_UID='1000', SUDO_USER=user.pw_name, SUDO_GID=str(user.pw_gid))
        validated = self.validate()
        with patch.object(launcher.os, 'getuid', return_value=0), \
             patch.object(launcher.os, 'geteuid', return_value=0), \
             patch.object(launcher.sys, 'argv', [launcher.ROOT_LAUNCHER]), \
             patch.object(launcher.pwd, 'getpwuid', return_value=user), \
             patch.object(launcher, 'trusted_file'), \
             patch.object(launcher, 'session_environment', return_value=validated), \
             patch.object(launcher.os, 'chdir'), \
             patch.object(launcher.subprocess, 'run', return_value=Mock(returncode=1)) as probe, \
             patch.object(launcher.os, 'execve') as execute:
            with self.assertRaises(launcher.SessionError):
                launcher.launch_root(env)
            execute.assert_not_called()
            self.assertEqual(probe.call_args.kwargs['user'], user.pw_uid)
            self.assertEqual(probe.call_args.kwargs['extra_groups'], [])

    def test_untrusted_code_file_rejected(self):
        # A user-owned temporary path is not a trusted root program.
        if self.uid == 0:
            self.skipTest('run tests as an unprivileged user')
        with self.assertRaises(launcher.SessionError):
            launcher.trusted_file(self.cookie)

    def test_privileged_environment_does_not_use_user_gtk_configuration(self):
        checked = []
        session = dict(self.validate(), USER='test', LOGNAME='test',
                       GTK_MODULES='/evil/module', XDG_CONFIG_HOME='/evil/config',
                       XDG_CACHE_HOME='/evil/cache', XDG_DATA_HOME='/evil/data',
                       SUDO_UID='1000', SUDO_USER='test', SUDO_GID='1000')
        clean = launcher.privileged_environment(session, checked.append)
        self.assertEqual(clean['HOME'], '/root')
        self.assertEqual(clean['USER'], 'root')
        self.assertEqual(clean['XDG_CONFIG_HOME'], '/root/.config')
        self.assertEqual(clean['XDG_DATA_HOME'], '/root/.local/share')
        self.assertEqual(clean['XDG_CACHE_HOME'], '/root/.cache')
        self.assertEqual(clean['XDG_CONFIG_DIRS'], '/etc/xdg')
        self.assertEqual(clean['XAUTHORITY'], str(self.cookie))
        self.assertNotIn('GTK_MODULES', clean)
        self.assertEqual(session['HOME'], str(self.home))
        self.assertIn('/root', checked)

    def test_privileged_directory_failure_prevents_execution(self):
        def reject(path):
            raise launcher.SessionError('unsafe root directory')
        with self.assertRaises(launcher.SessionError):
            launcher.privileged_environment(self.validate(), reject)

    def test_privileged_config_symlink_permissions_or_owner_are_rejected(self):
        for mode, owner in ((stat.S_IFLNK | 0o777, 0),
                            (stat.S_IFDIR | 0o777, 0),
                            (stat.S_IFDIR | 0o700, 1000)):
            with self.subTest(mode=mode, owner=owner), \
                 patch.object(launcher.Path, 'exists', return_value=True), \
                 patch.object(launcher.Path, 'lstat', return_value=Mock(st_mode=mode, st_uid=owner)):
                with self.assertRaises(launcher.SessionError):
                    launcher.privileged_environment({})

    def test_user_owned_symlink_to_root_binary_is_not_a_trusted_entrypoint(self):
        if self.uid == 0:
            self.skipTest('run tests as an unprivileged user')
        link = self.home / 'fake-system-entrypoint'
        link.symlink_to('/usr/bin/python3')
        with self.assertRaises(launcher.SessionError):
            launcher.trusted_file(link, executable=True)

    def test_successful_root_dispatch_uses_original_wrapper_with_root_home(self):
        import pwd
        user = pwd.getpwuid(self.uid)
        env = dict(self.env, SUDO_UID=str(self.uid), SUDO_USER=user.pw_name,
                   SUDO_GID=str(user.pw_gid))
        # Tests execute as an unprivileged Linux user, never real root.
        validated = self.validate()
        privileged = launcher.privileged_environment
        with patch.object(launcher.os, 'getuid', return_value=0), \
             patch.object(launcher.os, 'geteuid', return_value=0), \
             patch.object(launcher.sys, 'argv', [launcher.ROOT_LAUNCHER]), \
             patch.object(launcher.pwd, 'getpwuid', return_value=user), \
             patch.object(launcher, 'trusted_file'), \
             patch.object(launcher, 'session_environment', return_value=validated), \
             patch.object(launcher, 'privileged_environment', side_effect=lambda v: privileged(v, lambda p: None)), \
             patch.object(launcher, 'authority_file'), \
             patch.object(launcher.os, 'chdir'), \
             patch.object(launcher.subprocess, 'run', return_value=Mock(returncode=0)), \
             patch.object(launcher.os, 'execve') as execute:
            launcher.launch_root(env)
            self.assertEqual(execute.call_args.args[:2], ('/usr/bin/ubiquity', ['/usr/bin/ubiquity', 'gtk_ui']))
            self.assertEqual(execute.call_args.args[2]['HOME'], '/root')
            self.assertEqual(execute.call_args.args[2]['SUDO_UID'], str(user.pw_uid))


class LiveGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cmdline = Path(self.tmp.name) / 'cmdline'
        self.mountinfo = Path(self.tmp.name) / 'mountinfo'
        self.cmdline.write_text('boot=casper username=caram')
        self.mountinfo.write_text('1 0 0:1 / / rw - overlay overlay rw\n'
                                  '2 1 7:0 / /rofs ro - squashfs /dev/loop0 ro\n'
                                  '3 1 8:1 / /cdrom ro - vfat /dev/sda1 ro\n')

    def check(self):
        launcher.require_live_session(self.cmdline, self.mountinfo)

    def test_valid_live_overlay_with_extracted_usb_is_allowed(self):
        self.check()

    def test_installed_root_rejected_even_with_casper_token(self):
        self.mountinfo.write_text('1 0 8:1 / / rw - ext4 /dev/vda1 rw\n')
        with self.assertRaises(launcher.SessionError):
            self.check()

    def test_boot_token_must_match_exactly(self):
        self.cmdline.write_text('notboot=casper quiet')
        with self.assertRaises(launcher.SessionError):
            self.check()

    def test_writable_or_non_squashfs_lower_root_rejected(self):
        for lower in ('2 1 7:0 / /rofs rw - squashfs /dev/loop0 rw\n',
                      '2 1 8:1 / /rofs ro - ext4 /dev/vda1 ro\n'):
            self.mountinfo.write_text('1 0 0:1 / / rw - overlay overlay rw\n' + lower)
            with self.assertRaises(launcher.SessionError):
                self.check()

    def test_malformed_or_missing_kernel_evidence_rejected(self):
        self.mountinfo.write_text('malformed\n')
        with self.assertRaises(launcher.SessionError):
            self.check()
        self.cmdline.unlink()
        with self.assertRaises(launcher.SessionError):
            self.check()

    def test_nonlive_user_never_invokes_sudo(self):
        runner, validator = Mock(), Mock()
        with patch.object(launcher, 'require_live_session', side_effect=launcher.SessionError('not live')):
            with self.assertRaises(launcher.SessionError):
                launcher.launch_user({}, 1000, '/home/test', runner, validator)
        runner.assert_not_called()
        validator.assert_not_called()

    def test_nonlive_root_never_probes_or_executes(self):
        with patch.object(launcher.os, 'getuid', return_value=0), \
             patch.object(launcher.os, 'geteuid', return_value=0), \
             patch.object(launcher.sys, 'argv', [launcher.ROOT_LAUNCHER]), \
             patch.object(launcher, 'require_live_session', side_effect=launcher.SessionError('not live')), \
             patch.object(launcher.subprocess, 'run') as probe, \
             patch.object(launcher.os, 'execve') as execute:
            with self.assertRaises(launcher.SessionError):
                launcher.launch_root({})
        probe.assert_not_called()
        execute.assert_not_called()


if __name__ == '__main__':
    unittest.main()
