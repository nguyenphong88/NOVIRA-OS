import importlib.util
import os
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('launcher', Path(__file__).parents[1] / 'src/launcher.py')
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


class SessionTests(unittest.TestCase):
    def setUp(self):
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
                         ['/usr/bin/sudo', '--', launcher.ROOT_LAUNCHER])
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


if __name__ == '__main__':
    unittest.main()
