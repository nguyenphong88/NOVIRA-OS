import hashlib
import importlib.util
import os
from pathlib import Path
import tempfile
import sys
import types
import unittest
from unittest import mock

ADAPTER = Path(__file__).parents[1] / "cinnamon_adapter.py"
FIXTURE = b'''calls = []
def restore(context, applied=None):
    for item in applied:
        context.append(item)
def main():
    restore(calls, {
        "20260803120000_apply_three_dock_taskbar",
        "20260804223346_change_default_wallpaper",
        "20261120100200_lunar_calendar",
        "20261123120000_hidden_password_typing",
        "20261124180000_tray_icons_keep_their_place",
    })
    return calls
'''


class CinnamonAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        target = base / "cinnamon_patches.py"
        target.write_bytes(ADAPTER.read_bytes())
        self.original = base / "cinnamon_patches.py.customos-upstream"
        self.original.write_bytes(FIXTURE)
        self.original.chmod(0o644)
        spec = importlib.util.spec_from_file_location("tested_cinnamon_adapter", target)
        self.adapter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.adapter)
        # Tests run unprivileged; simulate root ownership only for fixture file.
        actual_stat = Path.stat
        def stat(path, *args, **kwargs):
            result = actual_stat(path, *args, **kwargs)
            if path == self.original:
                fields = list(result)
                fields[4] = 0
                return os.stat_result(fields)
            return result
        self.owner = mock.patch.object(Path, "stat", stat)
        self.owner.start()
        self.addCleanup(self.owner.stop)

    def reviewed_fixture(self):
        self.adapter.ORIGINAL_SHA256 = hashlib.sha256(FIXTURE).hexdigest()

    def test_trigger_entrypoint_filters_taskbar_branding_but_keeps_password_and_calendar(self):
        self.reviewed_fixture()
        self.assertEqual(set(self.adapter.main()), self.adapter.ALLOWED_MIGRATIONS)

    def test_imported_restore_filters_explicit_or_implicit_selection(self):
        self.reviewed_fixture()
        result = []
        self.adapter.restore(result)
        self.assertEqual(set(result), self.adapter.ALLOWED_MIGRATIONS)
        result = []
        self.adapter.restore(result, {"20260803120000_apply_three_dock_taskbar", "20261123120000_hidden_password_typing"})
        self.assertEqual(result, ["20261123120000_hidden_password_typing"])

    def test_unreviewed_source_fails_closed_before_execution(self):
        self.assertEqual(self.adapter.main(), 1)
        self.reviewed_fixture()
        self.original.write_bytes(FIXTURE + b'\nraise AssertionError("must never execute")\n')
        self.assertEqual(self.adapter.main(), 1)

    def test_symlink_or_writable_original_fails_closed(self):
        self.reviewed_fixture()
        self.original.chmod(0o666)
        self.assertEqual(self.adapter.main(), 1)
        self.original.unlink()
        self.original.symlink_to(ADAPTER)
        self.assertEqual(self.adapter.main(), 1)

    def test_actual_pinned_trigger_main_runs_only_reviewed_migrations(self):
        source_root = Path(os.environ.get("CARAMOS_SOURCE_ROOT", "/home/builder/src/CaramOS"))
        source = source_root / "packages/caramos-ota/usr/lib/python3/dist-packages/caramos_ota_update/cinnamon_patches.py"
        if not source.is_file():
            self.skipTest("provide CARAMOS_SOURCE_ROOT for pinned-source integration")
        data = source.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.adapter.ORIGINAL_SHA256)
        self.original.write_bytes(data)
        calls = []
        modules = {}
        def module(name, **values):
            value = types.ModuleType(name)
            value.__dict__.update(values)
            modules[name] = value
        module("caramos_ota.logging_utils", init_log=lambda: None, log_error=lambda message: self.fail(message))
        module("caramos_ota_update.context", MigrationContext=lambda: calls)
        module("caramos_ota_update.ledger", MigrationLedgerError=RuntimeError,
               load_ledger=lambda: {"fixture": True}, applied_ids=lambda ledger: {
                   *self.adapter.ALLOWED_MIGRATIONS,
                   "20260803120000_apply_three_dock_taskbar",
                   "20260804223346_change_default_wallpaper",
               })
        # Stub only each migration's filesystem-writing restore; execute the
        # actual pinned trigger/ledger dispatch and the packaged policy adapter.
        for migration in self.adapter.ALLOWED_MIGRATIONS:
            module("caramos_ota_update.migrations." + migration + ".migration",
                   restore=lambda context, selected=migration: context.append(selected))
        with mock.patch.dict(sys.modules, modules), mock.patch("os.geteuid", return_value=0):
            self.assertEqual(self.adapter.main(), 0)
        self.assertEqual(set(calls), self.adapter.ALLOWED_MIGRATIONS)


if __name__ == "__main__":
    unittest.main()
