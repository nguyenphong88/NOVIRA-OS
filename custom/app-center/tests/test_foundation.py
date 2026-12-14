import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import build
spec = importlib.util.spec_from_file_location('artcraft_recipe', HERE / 'src/artcraft_recipe.py')
recipe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recipe)
UPSTREAM = Path(os.environ.get('CUSTOMOS_UPSTREAM_APP_CENTER', HERE.parents[1] / 'packages/caramos-app-center'))
sys.path.insert(0, str(UPSTREAM / 'usr/lib/python3/dist-packages'))
from caramos_app_center.catalog import parse_catalog

@unittest.skipUnless(os.name == 'posix', 'Linux upstream path/module semantics required')
class Foundation(unittest.TestCase):
    def setUp(self):
        self.source = UPSTREAM / 'usr/share/caramos-app-center/catalog.json'
        self.original = json.loads(self.source.read_text(encoding='utf-8'))

    def test_real_upstream_parser_and_retained_installed_metadata(self):
        data = build.catalog(self.original)
        parsed = parse_catalog(data, None)
        self.assertEqual(parsed.app('artcraft-launcher').recipe, 'artcraft-launcher')
        for app in ('caramos-business', 'chitup-office', 'ky-so-da-nang', 'libreoffice', 'obsidian', 'onlyoffice', 'teams', 'wps-office', 'zalo-full'):
            self.assertIn(app, parsed.apps)
            self.assertFalse(any(app in s.apps for s in parsed.steps))
        self.assertTrue(all(not s.default for s in parsed.steps))
        self.assertEqual(parsed.app('misterdownloadmanager').recipe, 'misterdownloadmanager')
        self.assertEqual(len(parsed.apps), len(self.original['apps']) + 2)
        self.assertEqual(build.catalog(self.original), data)  # no caller mutation

    def test_unknown_catalog_refused_before_packaging(self):
        changed = copy.deepcopy(self.original)
        changed['apps'][0]['name'] = 'Unexpected source update'
        with self.assertRaisesRegex(ValueError, 'Unknown upstream'):
            build.catalog(changed)

    def test_package_stage_does_not_replace_backends_or_protected_list(self):
        if os.name != 'posix':
            self.skipTest('Linux symlink/mode semantics required')
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            build.stage(root, self.source)
            link = root / build.ENTRY.lstrip('/')
            self.assertTrue(link.is_symlink())
            self.assertEqual(link.resolve(), root / 'usr/share/customos/app-center/catalog.json')
            self.assertEqual(link.read_bytes(), (root / 'usr/share/customos/app-center/catalog.json').read_bytes())
            names = [str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()]
            self.assertFalse(any('protected.json' in n or 'dist-packages' in n or 'autostart' in n for n in names))
            self.assertEqual((root / 'usr/share/caramos-app-center/recipes/artcraft-launcher').stat().st_mode & 0o777, 0o755)

    def test_bad_checksum_prevents_package_metadata_execution(self):
        with tempfile.TemporaryDirectory() as temp:
            deb = Path(temp) / 'bad.deb'
            deb.write_bytes(b'untrusted data')
            with patch.object(recipe, 'run') as run:
                with self.assertRaisesRegex(RuntimeError, 'checksum'):
                    recipe.verify(deb)
                run.assert_not_called()

    def test_exact_package_identity_required_after_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            deb = Path(temp) / 'test.deb'
            deb.write_bytes(b'test')
            import hashlib
            with patch.object(recipe, 'SIZE', 4), patch.object(recipe, 'SHA256', hashlib.sha256(b'test').hexdigest()):
                for identity in [('other', recipe.VERSION, recipe.ARCH), (recipe.PACKAGE, '99', recipe.ARCH),
                                 (recipe.PACKAGE, recipe.VERSION, 'arm64')]:
                    with patch.object(recipe, 'run', side_effect=identity):
                        with self.assertRaisesRegex(RuntimeError, 'identity'):
                            recipe.verify(deb)

    def test_oversized_download_cannot_reach_verify(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(recipe, 'SIZE', 3), \
                patch.object(recipe.urllib.request.OpenerDirector, 'open', return_value=io.BytesIO(b'four')), \
                patch.object(recipe, 'verify') as verify:
            with self.assertRaisesRegex(RuntimeError, 'exceeds'):
                recipe.fetch(Path(temp))
            verify.assert_not_called()

    def test_redirects_reject_downgrade_and_foreign_host_before_request(self):
        handler = recipe.OfficialRedirects()
        request = recipe.urllib.request.Request(recipe.URL)
        for url in ('http://github.com/file', 'https://evil.invalid/file', 'https://github.com:8443/file',
                    'https://attacker@github.com/file'):
            with self.assertRaisesRegex(RuntimeError, 'official HTTPS'):
                handler.redirect_request(request, None, 302, 'redirect', {}, url)
        redirected = handler.redirect_request(request, None, 302, 'redirect', {}, 'https://release-assets.githubusercontent.com/file')
        self.assertEqual(redirected.full_url, 'https://release-assets.githubusercontent.com/file')

    def test_newer_installed_version_is_not_downgraded_or_downloaded(self):
        calls = [subprocess.CompletedProcess([], 0, 'installed\n99.0-1', ''), subprocess.CompletedProcess([], 0)]
        with patch.object(recipe, 'run', return_value='amd64'), patch.object(recipe.subprocess, 'run', side_effect=calls), \
                patch.object(recipe, 'fetch') as fetch:
            with self.assertRaisesRegex(RuntimeError, 'downgrade'):
                recipe.install()
            fetch.assert_not_called()

    def test_install_preserves_no_remove_and_uses_only_verified_file(self):
        calls = []
        def fake_run(args, **kwargs):
            calls.append(args)
            return subprocess.CompletedProcess(args, 1 if 'dpkg-query' in args[0] else 0, '', '')
        with patch.object(recipe, 'run', return_value='amd64'), patch.object(recipe.subprocess, 'run', side_effect=fake_run), \
                patch.object(recipe, 'fetch', return_value=Path('/private/verified.deb')):
            recipe.install()
        apt = calls[-1]
        self.assertIn('--no-remove', apt)
        self.assertEqual(apt[-1], '/private/verified.deb')
        self.assertNotIn('--allow-unauthenticated', apt)

    def test_remove_delegates_to_existing_protected_backend(self):
        from caramos_app_center import helper
        with patch.object(helper, 'load_catalog') as unused, \
                patch('caramos_app_center.catalog.load_catalog', return_value='catalog'), \
                patch.object(helper, 'Helper') as cls:
            cls.return_value.dispatch.return_value = 1
            with self.assertRaisesRegex(RuntimeError, 'protected removal'):
                recipe.remove()
            request = cls.return_value.dispatch.call_args.args[0]
            self.assertEqual((request.action, request.args), ('pkg-remove', ('artcraft-launcher',)))

    @unittest.skipUnless(os.name == 'posix', 'Linux DPKG required')
    def test_real_temporary_root_package_lifecycle_and_foreign_diversion_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            stage = base / 'stage'
            build.stage(stage, self.source)
            root = base / 'root'
            (root / 'var/lib/dpkg').mkdir(parents=True)
            (root / 'var/lib/dpkg/status').write_text('')
            original = root / build.ENTRY.lstrip('/')
            original.parent.mkdir(parents=True)
            original.write_text('original catalog')
            deb = base / 'catalog.deb'
            subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(stage), str(deb)], check=True, capture_output=True)
            def dpkg(*args, check=True):
                return subprocess.run(['dpkg', '--root', str(root), '--force-not-root', '--force-script-chrootless',
                                       '--force-depends', *args], check=check, capture_output=True, text=True)
            dpkg('--install', str(deb))
            self.assertTrue(original.is_symlink())
            self.assertEqual(json.loads(original.read_text())['schema'], 1)
            dpkg('--install', str(deb))
            # Simulate a newer original catalog arriving at the diversion target.
            Path(str(original) + '.customos-upstream').write_text('latest upstream catalog')
            dpkg('--remove', build.PACKAGE)
            self.assertEqual(original.read_text(), 'latest upstream catalog')
            dpkg('--purge', build.PACKAGE)
            env = {**os.environ, 'DPKG_ROOT': str(root)}
            subprocess.run(['dpkg-divert', '--package', 'foreign-owner', '--add', '--rename', '--divert',
                            build.ENTRY + '.foreign', build.ENTRY], check=True, capture_output=True, env=env)
            failed = dpkg('--install', str(deb), check=False)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn('foreign catalog diversion', failed.stderr)
            self.assertEqual(Path(str(original) + '.foreign').read_text(), 'latest upstream catalog')

if __name__ == '__main__':
    unittest.main()
