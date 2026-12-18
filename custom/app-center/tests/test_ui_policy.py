import ast
import importlib.util
import json
import os
from pathlib import Path
import posixpath
import shutil
import socket
import subprocess
import sys
import tempfile
import types
import unittest
from xml.etree import ElementTree
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import build
import build_ui
UPSTREAM = Path(os.environ.get('CUSTOMOS_UPSTREAM_APP_CENTER', HERE.parents[1] / 'packages/caramos-app-center'))
sys.path.insert(0, str(UPSTREAM / 'usr/lib/python3/dist-packages'))
from caramos_app_center.catalog import parse_catalog
spec = importlib.util.spec_from_file_location('caramos_app_center.customos_policy', HERE / 'src/customos_policy.py')
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
craft_spec = importlib.util.spec_from_file_location(
    'caramos_app_center.ui.novira_craft', HERE / 'src/novira_craft.py')
craft = importlib.util.module_from_spec(craft_spec)
craft_spec.loader.exec_module(craft)

class WindowsPrivacy(unittest.TestCase):
    def patched(self, module):
        path = UPSTREAM / build_ui.BASE / module
        return build_ui.patched(module, path.read_text(encoding='utf8'))

    def test_no_windows_report_controls_or_call_sites(self):
        window = self.patched('ui/window.py')
        page = self.patched('ui/windowspage.py')
        for call in ('windows_files.send_report', 'windows_files.load_alternatives',
                     'windows_files.always_send', 'windows_files.set_always_send'):
            self.assertNotIn(call, window)
        for control in ('_ask_section(', '_always_send(', 'look.software.url'):
            self.assertNotIn(control, page.split('def windows_page(')[1])

    def test_local_windows_recommendations_even_with_previous_opt_in(self):
        tree = ast.parse(self.patched('ui/window.py'))
        method, = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                   and n.name == '_look_at_windows_file']
        win = Mock()
        win.always_send.return_value = True
        win.look_at.return_value = types.SimpleNamespace(vietnamese_input=False, installer=True,
            suggestions=[types.SimpleNamespace(catalog_id=i) for i in ('', 'wps-office', 'vlc')])
        catalog = Mock()
        catalog.apps = {'vlc': Mock(id='vlc', preinstalled=False)}
        idle = Mock()
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(windows_files=win, GLib=types.SimpleNamespace(idle_add=idle),
                       data_dir=lambda: Path(tmp), browse_catalog=lambda c: catalog,
                       Choice=Mock(), Asking=Mock())
            exec(compile(ast.Module(body=[method], type_ignores=[]), 'worker', 'exec'), env)
            for body in ('{}', 'not-json'):
                (Path(tmp) / 'alternatives.json').write_text(body, encoding='utf8')
                env['_look_at_windows_file'](Mock(installed=set()), 1, 'dummy.exe')
                self.assertEqual(len(idle.call_args.args[3]), 1)
                self.assertIs(idle.call_args.args[4], False)
            win.always_send.assert_not_called()
            win.send_report.assert_not_called()
            win.load_alternatives.assert_not_called()


class AppIcon(unittest.TestCase):
    def test_feedback_disabled_even_if_helper_installed(self):
        source = (UPSTREAM/build_ui.BASE/'problem.py').read_text(encoding='utf8')
        tree = ast.parse(build_ui.patched('problem.py', source))
        env = {}
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name in ('ask_for_help', 'help_available'):
                node.decorator_list = []
                exec(compile(ast.Module(body=[node], type_ignores=[]), 'feedback', 'exec'), env)
        self.assertIs(env['help_available'](), False)
        self.assertIs(env['ask_for_help']('install', [], {}, {}, 'synthetic'), False)
        page = (UPSTREAM/build_ui.BASE/'ui/windowspage.py').read_text(encoding='utf8')
        self.assertNotIn('vietnamlinuxfamily.net', build_ui.patched('ui/windowspage.py', page))

    def test_icon_payload_and_all_staged_ui_references(self):
        with tempfile.TemporaryDirectory() as temp:
            tree = Path(temp) / 'upstream'
            root = Path(temp) / 'payload'
            for name in build_ui.HASHES:
                rel = build_ui.DESKTOP if name == 'desktop' else f'{build_ui.BASE}/{name}'
                # Simulate Linux checkout even on Git for Windows. Builder still checks exact hashes.
                (tree / rel).parent.mkdir(parents=True, exist_ok=True)
                (tree / rel).write_bytes((UPSTREAM / rel).read_bytes().replace(b'\r\n', b'\n'))
            build_ui.stage(root, tree)
            child = root / build_ui.BASE / 'ui/novira_craft.py'
            for module in ('novira_windows.py', 'bridge_client.py'):
                file = child.parent / module
                compile(file.read_text(encoding='utf8'), str(file), 'exec')
            self.assertIn('"installed", "bridge", "updates"', (child.parent / 'shell.py').read_text(encoding='utf8'))
            self.assertIn('return WindowsApps()', (child.parent / 'window.py').read_text(encoding='utf8'))
            compile(child.read_text(encoding='utf8'), str(child), 'exec')
            self.assertIn('search_group(self, self.query, self.category)',
                          (child.parent / 'search.py').read_text(encoding='utf8'))
            self.assertIn('picker_rows(self, step.id)',
                          (child.parent / 'wizard.py').read_text(encoding='utf8'))
            icon = root / build_ui.ICON
            self.assertFalse(icon.is_symlink())
            self.assertEqual(ElementTree.parse(icon).getroot().get('viewBox'), '0 0 64 64')
            self.assertIn('Icon=' + icon.stem, (root / build_ui.DESKTOP).read_text(encoding='utf8'))
            for path in (root / build_ui.BASE / 'ui').glob('*.py'):
                text = path.read_text(encoding='utf8')
                self.assertNotIn('caramos-logo', text)
                if path.name in ('common.py', 'window.py', 'shell.py', 'installed.py'):
                    self.assertIn(icon.stem, text)


class BrandPolicy(unittest.TestCase):
    """Plain-text branding has no GTK display or Linux package dependency."""
    def test_current_schema2_novira_brand_and_legacy_schema1(self):
        current = json.loads((HERE.parents[1] / 'custom/branding/brand.json').read_text(encoding='utf-8'))
        self.assertEqual(current['schema_version'], 2)
        self.assertEqual(current['product_name'], 'NOVIRA')
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / 'brand.json'
            with patch.object(policy, 'BRAND_FILE', file):
                for data in (current, {'schema_version': 1, 'product_name': 'Legacy OS'}):
                    file.write_text(json.dumps(data), encoding='utf-8')
                    name = data['product_name']
                    self.assertEqual(policy.product_name(), name)
                    for vietnamese in (False, True):
                        with patch.object(policy, 'prefers_vietnamese', return_value=vietnamese):
                            self.assertEqual(policy.app_name(), f'Kho ứng dụng {name}' if vietnamese else f'{name} App Center')
                            self.assertEqual(policy.live_session_notice().count(name), 2)
                    self.assertIn('Vietnam Linux Family', policy.developer_credit())

    def test_invalid_brand_shapes_versions_and_text_fall_back(self):
        invalid = [[], None, 'NOVIRA', 2, {}]
        invalid.extend({'schema_version': value, 'product_name': 'NOVIRA'}
                       for value in (None, True, False, 1.0, 2.0, '2', 0, 3))
        invalid.extend({'schema_version': 2, 'product_name': value}
                       for value in (None, [], {}, 123, '', '   ', 'X' * 81,
                                     'Unsafe\nTitle', 'Unsafe\tTitle', 'Unsafe\x00Title',
                                     'Unsafe\x7fTitle', 'Unsafe\u0085Title', 'Unsafe\u2028Title',
                                     'Unsafe\ud800Title'))
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / 'brand.json'
            with patch.object(policy, 'BRAND_FILE', file):
                self.assertEqual(policy.product_name(), 'NOVIRA')  # Missing file.
                for data in invalid:
                    with self.subTest(data=repr(data)):
                        file.write_text(json.dumps(data), encoding='utf-8')
                        self.assertEqual(policy.product_name(), 'NOVIRA')
                for malformed in ('invalid json', '{', '\ufeff{}'):
                    file.write_text(malformed, encoding='utf-8')
                    self.assertEqual(policy.product_name(), 'NOVIRA')
                file.write_bytes(b'\xff\xfe')
                self.assertEqual(policy.product_name(), 'NOVIRA')

    def test_metacharacters_are_literal_in_plain_text_ui_not_double_escaped(self):
        # The patched title, About fields and Live warning use plain-text GTK
        # properties; escaping here would show visible &amp;/&lt; to the user.
        name = '<NOVIRA> & "Tiếng Việt" {name}'
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / 'brand.json'
            file.write_text(json.dumps({'schema_version': 2, 'product_name': name}), encoding='utf-8')
            with patch.object(policy, 'BRAND_FILE', file), \
                    patch.object(policy, 'prefers_vietnamese', return_value=False):
                self.assertEqual(policy.product_name(), name)
                self.assertEqual(policy.app_name(), name + ' App Center')
                self.assertEqual(policy.live_session_notice().count(name), 2)
                self.assertNotIn('&amp;', policy.live_session_notice())
        common = (UPSTREAM / build_ui.BASE / 'ui/common.py').read_text(encoding='utf-8')
        tree = ast.parse(common)
        functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
        for function in ('label', 'secondary', 'paragraph'):
            self.assertFalse(any(isinstance(node, ast.Attribute) and node.attr == 'set_markup'
                                 for node in ast.walk(functions[function])))
        label_calls = [node for node in ast.walk(functions['label'])
                       if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                       and isinstance(node.func.value, ast.Name) and node.func.value.id == 'Gtk'
                       and node.func.attr == 'Label']
        self.assertTrue(label_calls)
        self.assertTrue(all(any(keyword.arg == 'label' and isinstance(keyword.value, ast.Name)
                                and keyword.value.id == 'text' for keyword in call.keywords)
                            for call in label_calls))

class OfflineCatalogGate(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / 'catalog.json'
        source = UPSTREAM / build.ENTRY.lstrip('/')
        self.payload = build.catalog_payload(source).encode('utf-8')
        self.file.write_bytes(self.payload)
        pin = patch.object(policy, 'CATALOG_FILE', self.file)
        pin.start()
        self.addCleanup(pin.stop)
        if os.name == 'nt':
            # The inherited parser checks Linux /opt paths with os.path.normpath.
            # Isolate POSIX path semantics to that module on the Windows dev host.
            linux_paths = patch('caramos_app_center.catalog.os', types.SimpleNamespace(path=posixpath, environ=os.environ))
            linux_paths.start()
            self.addCleanup(linux_paths.stop)

    def test_craft_discovery_requires_a_visible_launcher_and_no_child_packages(self):
        original = policy.load_packaged_catalog()
        catalog = policy.browse_catalog(original)
        def names(query='', category=''):
            return [entry[1] for entry in craft.matches(catalog, query, category)]
        self.assertEqual(names('', 'office'), ['WordCraft', 'GridCraft', 'DeckCraft', 'PdfCraft'])
        self.assertEqual(names('', 'graphics'), ['PhotoCraft', 'VectorCraft'])
        self.assertEqual(names('bang tinh'), ['GridCraft'])
        self.assertEqual(names('đồ họa'), ['VectorCraft'])
        self.assertEqual(names('PHOTO CRAFT'), ['PhotoCraft'])
        self.assertEqual(names('word', 'graphics'), [])
        self.assertEqual(names('ArtCraft', 'tools'), [])
        self.assertEqual(len(names('ArtCraft')), 6)
        self.assertTrue(all(name.lower() not in original.apps for name in names()))
        with patch.object(policy, 'HIDDEN_BROWSE', policy.HIDDEN_BROWSE | {'artcraft-launcher'}):
            catalog = policy.browse_catalog(original)
            self.assertEqual(names('WordCraft'), [])

    def test_craft_rows_use_only_launcher_even_after_installation_changes(self):
        window = Mock(installed=set(), catalog=policy.browse_catalog(policy.load_packaged_catalog()))
        view = Mock(catalog=window.catalog)
        view.get_root.return_value = window
        gi = types.ModuleType('gi')
        gi.repository = Mock()
        button = gi.repository.Gtk.Button.return_value
        with patch.dict(sys.modules, {'gi': gi, 'gi.repository': gi.repository}), \
                patch.object(craft, 'prefers_vietnamese', return_value=True):
            for step in view.catalog.steps:
                rows = list(craft.picker_rows(view, step.id))
                self.assertEqual(len(rows), {'office': 4, 'media': 2}.get(step.id, 0))
            self.assertEqual(gi.repository.Adw.ActionRow.call_count, 6)
            self.assertIsNone(craft.search_group(view, 'WordCraft', 'graphics'))
            self.assertIsNotNone(craft.search_group(view, 'WordCraft', 'office'))
            self.assertEqual(gi.repository.Adw.ActionRow.call_args.kwargs['subtitle'], 'Soạn thảo văn bản')
            help_callback = button.connect.call_args_list[-2].args[1]
            help_callback(button)
            help_dialog = gi.repository.Adw.AlertDialog
            self.assertIn('tài liệu trống', help_dialog.call_args.kwargs['body'])
            self.assertIn('Chế độ gõ mặc định', help_dialog.call_args.kwargs['body'])
            self.assertIn('lặp hoặc mất', help_dialog.call_args.kwargs['body'])
            help_dialog.return_value.present.assert_called_once_with(window)
            window._launch.assert_not_called()
            window.show_section.assert_not_called()
            with patch.object(craft, 'prefers_vietnamese', return_value=False):
                craft.search_group(view, 'GridCraft', '')
                self.assertEqual(gi.repository.Adw.ActionRow.call_args.kwargs['subtitle'], 'Spreadsheets')
                craft.wordcraft_input_help(window)
                self.assertIn('blank document', help_dialog.call_args.kwargs['body'])
                self.assertIn('Default Typing', help_dialog.call_args.kwargs['body'])
                self.assertIn('duplicated or dropped', help_dialog.call_args.kwargs['body'])
            clicked = button.connect.call_args.args[1]
            clicked(button)
            window._launch.assert_not_called()
            window.show_section.assert_called_once_with('search')
            window.search_view.open_catalog_app.assert_called_once_with(window.catalog.app('artcraft-launcher'))
            window.installed.add('artcraft-launcher')
            clicked(button)
            window._launch.assert_called_once_with('ai.storyteller.artcraft-launcher.desktop')
            window._store_action.assert_not_called()

    def test_selection_matches_picker_search_categories_and_detail(self):
        # Keep the owner's selection independent of both build.py and UI constants.
        hidden = {'onlyoffice', 'chitup-office', 'wps-office', 'libreoffice',
                  'obsidian', 'caramos-business', 'ky-so-da-nang', 'teams', 'zalo-full'}
        original = json.loads((UPSTREAM / build.ENTRY.lstrip('/')).read_text(encoding='utf-8'))
        ids = {item['id'] for item in original['apps']}
        self.assertEqual(len(ids), 51)
        self.assertEqual(policy.OWNER_HIDDEN, hidden)
        pending = {'caramos-ky-so', 'vgca-xeonline', 'veyon-4-11', 'veyon-4-7'}
        expected = (ids - hidden - pending) | {'artcraft-launcher', 'misterdownloadmanager'}
        self.assertEqual(len(expected), 40)
        with patch.object(socket.socket, 'connect', side_effect=AssertionError('network forbidden')), \
                patch.object(socket, 'getaddrinfo', side_effect=AssertionError('DNS forbidden')):
            catalog = policy.load_packaged_catalog()
            provider = policy.LocalCatalog(catalog)
            self.addCleanup(provider.pool.shutdown)
            self.assertCountEqual((key for step in provider.catalog.steps for key in step.apps), expected)
            self.assertTrue(all(not step.default and not step.link and not step.web_category
                                for step in provider.catalog.steps))
            self.assertCountEqual((a.slug for a in provider.search('').apps), expected)
            by_category = []
            for category in provider.categories():
                result = provider.search('', category.slug)
                self.assertEqual(category.app_count, len(result.apps))
                by_category.extend(a.slug for a in result.apps)
            self.assertCountEqual(by_category, expected)
            for key in hidden:
                self.assertIn(key, catalog.apps)
                self.assertNotIn(key, (a.slug for a in provider.search(key).apps))
                with self.assertRaises(policy.ApiError):
                    provider.detail(key)
            for key in expected:
                detail = provider.detail(key)
                self.assertEqual(detail.app.slug, key)
                self.assertFalse(detail.app.icon_url or detail.app.download_url or detail.screenshots)

    def test_session_locale_priority_and_fallback_without_mocking_language(self):
        catalog = policy.load_packaged_catalog()
        for session, lang in (({'LANG': 'vi_VN.UTF-8'}, 'vi'),
                              ({'LANG': 'en_US.UTF-8'}, 'en'),
                              ({'LANG': 'fr_FR.UTF-8'}, 'en'),
                              ({'LC_MESSAGES': 'vi_VN', 'LANG': 'en_US'}, 'vi'),
                              ({'LC_ALL': 'C', 'LANG': 'vi_VN'}, 'en'),
                              ({'LANGUAGE': 'en:vi', 'LC_ALL': 'vi_VN.UTF-8'}, 'en')):
            with self.subTest(session=session), patch.dict(os.environ, session, clear=True), \
                    patch.object(policy, 'BRAND_FILE', HERE.parent / 'branding/brand.json'):
                self.assertEqual(policy.app_name(), 'Kho ứng dụng NOVIRA' if lang == 'vi' else 'NOVIRA App Center')
                local = policy.LocalCatalog(catalog)
                self.addCleanup(local.pool.shutdown)
                for key in ('artcraft-launcher', 'misterdownloadmanager'):
                    summary = catalog.apps[key].summary[lang]
                    self.assertEqual(local.detail(key).app.short_desc, summary)
                    self.assertEqual(local.search(key).apps[0].short_desc, summary)

    def test_patched_entry_point_and_offline_artcraft_search(self):
        source = (UPSTREAM / build_ui.BASE / 'ui/app.py').read_text(encoding='utf-8')
        text = build_ui.patched('ui/app.py', source)
        compile(text, 'app.py', 'exec')
        self.assertIn('catalog = load_packaged_catalog()', text)
        self.assertNotIn('data_dir()', text)
        with patch.dict(os.environ, {'CARAMOS_APP_CENTER_DATA': 'untrusted'}), \
                patch.object(socket.socket, 'connect', side_effect=AssertionError('network forbidden')):
            catalog = policy.load_packaged_catalog()
            local = policy.LocalCatalog(catalog)
            self.addCleanup(local.pool.shutdown)
            self.assertEqual([a.slug for a in local.search('ArtCraft').apps], ['artcraft-launcher'])
            self.assertEqual([a.slug for a in local.search('Mister Download Manager').apps], ['misterdownloadmanager'])
            for key in policy.HIDDEN_BROWSE:
                self.assertIn(key, catalog.apps)
                self.assertNotIn(key, local.catalog.apps)

    def test_unreviewed_or_missing_bytes_never_reach_parser(self):
        changed = self.payload.replace(b'ArtCraft Launcher', b'BadCraft Launcher', 1)
        self.assertNotEqual(changed, self.payload)
        self.assertEqual(len(changed), len(self.payload))
        with patch.object(policy, 'parse_catalog') as parse:
            for raw in (changed, self.payload[:-1], self.payload + b' ', b'', None):
                if raw is None:
                    self.file.unlink()
                else:
                    self.file.write_bytes(raw)
                with self.assertRaisesRegex(policy.CatalogError, 'customos-app-catalog'):
                    policy.load_packaged_catalog()
            parse.assert_not_called()


@unittest.skipUnless(os.name == 'posix', 'Linux exact source/path and DPKG semantics required')
class UIPolicy(unittest.TestCase):
    def setUp(self):
        raw = json.loads((UPSTREAM / 'usr/share/caramos-app-center/catalog.json').read_text())
        self.catalog = parse_catalog(build.catalog(raw), None)

    def test_brand_name_is_central_and_invalid_data_falls_back(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / 'brand.json'
            with patch.object(policy, 'BRAND_FILE', file):
                file.write_text(json.dumps({'schema_version': 1, 'product_name': 'Renamed OS'}))
                self.assertEqual(policy.product_name(), 'Renamed OS')
                self.assertIn('Renamed OS', policy.app_name())
                self.assertIn('Vietnam Linux Family', policy.developer_credit())
                file.write_text(json.dumps({'schema_version': 1, 'product_name': 'Unsafe\nTitle'}))
                self.assertEqual(policy.product_name(), 'NOVIRA')
                file.write_text('invalid json')
                self.assertEqual(policy.product_name(), 'NOVIRA')

    def test_local_provider_matches_actual_search_contract_without_any_connection(self):
        with patch.object(socket.socket, 'connect', side_effect=AssertionError('network forbidden')), \
                patch.object(socket, 'create_connection', side_effect=AssertionError('network forbidden')):
            provider = policy.LocalCatalog(self.catalog)
            try:
                cats = provider.pool.submit(provider.categories).result(timeout=5)
                self.assertTrue(any(cat.slug == 'office' for cat in cats))
                page = provider.pool.submit(provider.search, 'ArtCraft').result(timeout=5)
                self.assertEqual([app.slug for app in page.apps], ['artcraft-launcher'])
                self.assertEqual((page.page, page.total_pages, page.total), (1, 1, 1))
                office = provider.search('', 'office')
                self.assertTrue(office.apps)
                self.assertTrue(all(app.category_slug == 'office' for app in office.apps))
                for site in office.apps:
                    self.assertIsNotNone(provider.catalog.app_for_site(site.flatpak_id, site.slug))
                self.assertEqual(provider.featured_only(), [])
                self.assertEqual(provider.home_picks(), [])
                self.assertIsNone(provider.icon_file('https://evil.invalid/icon'))
                self.assertIsNone(provider.screenshot('https://evil.invalid/shot'))
                provider.prefetch()
                self.assertEqual(provider.detail('artcraft-launcher').screenshots, ())
                self.assertEqual(provider.search('', page=2).apps, [])
            finally:
                provider.pool.shutdown(wait=True)

    def test_actual_live_warning_uses_renamed_product_in_both_languages_only_in_live(self):
        original = (UPSTREAM / build_ui.BASE / 'ui/wizard.py').read_text()
        text = build_ui.patched('ui/wizard.py', original)
        self.assertNotIn('CaramOS', text)
        tree = ast.parse(text)
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'WizardView')
        intro = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == '_intro')
        live = next(node for node in intro.body if isinstance(node, ast.If))
        module = ast.Module(body=[live], type_ignores=[])
        ast.fix_missing_locations(module)
        with patch.object(policy, 'product_name', return_value='Renamed OS'):
            for vietnamese in (False, True):
                with patch.object(policy, 'prefers_vietnamese', return_value=vietnamese):
                    for is_live in (False, True):
                        texts = []
                        namespace = {'texts': texts, 'firstrun': types.SimpleNamespace(is_live_session=lambda: is_live),
                                     'live_session_notice': policy.live_session_notice,
                                     'secondary': lambda value, _style: value, 'paragraph': lambda value: value}
                        exec(compile(module, '<actual patched live warning>', 'exec'), namespace)
                        if is_live:
                            self.assertEqual(len(texts), 1)
                            self.assertEqual(texts[0].count('Renamed OS'), 2)
                            self.assertIn('USB', texts[0])
                            self.assertIn('ứng dụng' if vietnamese else 'apps', texts[0])
                            self.assertNotIn('CaramOS', texts[0])
                        else:
                            self.assertEqual(texts, [])

    def test_browse_filter_preserves_original_installed_metadata_and_hides_optional_links(self):
        browse = policy.browse_catalog(self.catalog)
        for name in policy.HIDDEN_BROWSE:
            self.assertIn(name, self.catalog.apps)
            self.assertNotIn(name, browse.apps)
        self.assertTrue(all(step.link is None and step.web_category == '' for step in browse.steps))
        provider = policy.LocalCatalog(self.catalog)
        try:
            self.assertEqual(provider.search('libreoffice').apps, [])
            self.assertEqual(provider.search('wps').apps, [])
            self.assertEqual(provider.search('caramos-business').apps, [])
        finally:
            provider.pool.shutdown(wait=True)

    def test_exact_hash_gate_and_ui_only_payload_compile(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'stage'
            build_ui.stage(root, UPSTREAM)
            names = [str(path.relative_to(root)) for path in root.rglob('*') if path.is_file()]
            for name in ('helper.py', 'helper_actions.py', 'protected.py', 'protected.json', 'polkit'):
                self.assertFalse(any(name in path for path in names))
            for path in root.rglob('*.py'):
                compile(path.read_text(), str(path), 'exec')
            app = (root / build_ui.BASE / 'ui/app.py').read_text()
            self.assertIn('APP_ID = "net.vietnamlinuxfamily.CaramOSAppCenter"', app)
            desktop = (root / build_ui.DESKTOP).read_text()
            self.assertIn('Exec=/usr/bin/caramos-app-center\n', desktop)
            self.assertIn('StartupWMClass=caramos-app-center', desktop)
            fake = Path(temp) / 'changed'
            for name in build_ui.HASHES:
                file = fake / (build_ui.DESKTOP if name == 'desktop' else f'{build_ui.BASE}/{name}')
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes((UPSTREAM / file.relative_to(fake)).read_bytes())
            changed = fake / build_ui.BASE / 'ui/window.py'
            changed.write_text(changed.read_text() + '\n# source drift\n')
            with self.assertRaisesRegex(ValueError, 'Unknown upstream UI'):
                build_ui.stage(Path(temp) / 'reject', fake)
            self.assertFalse((Path(temp) / 'reject').exists())

    def test_patched_actual_window_methods_use_local_provider_and_offline_picker(self):
        original = (UPSTREAM / build_ui.BASE / 'ui/window.py').read_text()
        text = build_ui.patched('ui/window.py', original)
        tree = ast.parse(text)
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'MainWindow')
        keep = {'_apps_api', '_prefetch_when_online', 'show_wizard'}
        methods = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name in keep]
        module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), *methods], type_ignores=[])
        ast.fix_missing_locations(module)
        wizard = Mock(return_value=Mock())
        namespace = {'LocalCatalog': policy.LocalCatalog, 'browse_catalog': policy.browse_catalog, 'WizardView': wizard}
        exec(compile(module, '<actual patched UI methods>', 'exec'), namespace)
        fake = types.SimpleNamespace(catalog=self.catalog, _online=Mock(return_value=False), wizard=None,
                                     installed=set(), _install_from_wizard=Mock(), _remove_from_wizard=Mock(),
                                     _finish_wizard=Mock(), close=Mock(), first_run=False, agreed=set(),
                                     picker_memory=None, _find_apps=Mock(), _on_picker_map=Mock(), _set_page=Mock())
        api = namespace['_apps_api'](fake)
        try:
            self.assertIsInstance(api, policy.LocalCatalog)
        finally:
            api.pool.shutdown(wait=True)
        namespace['_prefetch_when_online'](fake)
        self.assertFalse(fake._prefetch_waiting)
        fake._online.assert_not_called()
        namespace['show_wizard'](fake)
        wizard.assert_called_once()
        fake._online.assert_not_called()
        fake._set_page.assert_called_once_with('wizard', fake.wizard)

    def test_real_ui_package_remove_restores_originals_and_foreign_diversion_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            stage = base / 'stage'
            build_ui.stage(stage, UPSTREAM)
            root = base / 'root'
            (root / 'var/lib/dpkg').mkdir(parents=True)
            (root / 'var/lib/dpkg/status').write_text('')
            paths = [build_ui.DESKTOP if name == 'desktop' else f'{build_ui.BASE}/{name}' for name in build_ui.HASHES]
            for path in paths:
                file = root / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text('original:' + path)
            deb = base / 'ui.deb'
            subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(stage), str(deb)], check=True, capture_output=True)
            def dpkg(*args, check=True):
                return subprocess.run(['dpkg', '--root', str(root), '--force-not-root', '--force-script-chrootless',
                                       '--force-depends', *args], check=check, capture_output=True, text=True)
            dpkg('--install', str(deb))
            self.assertIn('LocalCatalog', (root / build_ui.BASE / 'ui/window.py').read_text())
            dpkg('--install', str(deb))
            for path in paths:
                Path(str(root / path) + '.customos-upstream').write_text('latest:' + path)
            dpkg('--remove', build_ui.PACKAGE)
            for path in paths:
                self.assertEqual((root / path).read_text(), 'latest:' + path)
            dpkg('--purge', build_ui.PACKAGE)
            # Last path is foreign: complete preflight must prevent earlier diversions too.
            path = '/' + paths[-1]
            env = {**os.environ, 'DPKG_ROOT': str(root)}
            subprocess.run(['dpkg-divert', '--package', 'foreign', '--add', '--rename', '--divert', path + '.foreign', path],
                           env=env, check=True, capture_output=True)
            failed = dpkg('--install', str(deb), check=False)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn('foreign UI diversion', failed.stderr)
            self.assertFalse(Path(str(root / paths[0]) + '.customos-upstream').exists())

if __name__ == '__main__':
    unittest.main()
