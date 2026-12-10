import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("policy", Path(__file__).parents[1] / "build.py")
policy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(policy)


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.stage = self.base / "stage"
        policy.stage(self.stage)
        self.root = self.base / "root"
        (self.root / "var/lib/dpkg").mkdir(parents=True)
        (self.root / "var/lib/dpkg/status").touch()
        (self.root / "usr/bin").mkdir(parents=True)
        for path in policy.DIVERSION_PATHS:
            target = self.root / path.lstrip("/")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("original:" + path)
        self.env = dict(os.environ, DPKG_ROOT=str(self.root))

    def run_script(self, name, action, check=True):
        return subprocess.run(["sh", str(self.stage / "DEBIAN" / name), action],
                              env=self.env, capture_output=True, text=True, check=check)

    def divert(self, *args):
        return subprocess.run(["dpkg-divert", *args], env=self.env,
                              check=True, capture_output=True, text=True)

    def test_diversion_upgrade_remove_restores_bytes(self):
        self.run_script("preinst", "install")
        self.run_script("preinst", "upgrade")
        for path in policy.DIVERSION_PATHS:
            backup = self.root / (path.lstrip("/") + ".customos-upstream")
            self.assertEqual(backup.read_text(), "original:" + path)
            self.assertFalse((self.root / path.lstrip("/")).exists())
        self.run_script("postrm", "upgrade")
        self.assertTrue((self.root / "usr/bin/caramos-ota.customos-upstream").exists())
        self.run_script("postrm", "remove")
        for path in policy.DIVERSION_PATHS:
            self.assertEqual((self.root / path.lstrip("/")).read_text(), "original:" + path)
        self.assertEqual(self.divert("--list").stdout, "")

    def test_foreign_diversion_aborts_before_any_mutation(self):
        # Conflict deliberately last, proving preflight covers every path first.
        path = policy.DIVERSION_PATHS[-1]
        self.divert("--package", "other-policy", "--add", "--rename", path)
        before = self.divert("--list").stdout
        self.assertNotEqual(self.run_script("preinst", "install", False).returncode, 0)
        self.assertEqual(self.divert("--list").stdout, before)
        self.assertEqual((self.root / "usr/bin/caramos-ota").read_text(), "original:/usr/bin/caramos-ota")

    def test_occupied_backup_is_never_overwritten(self):
        path = self.root / "usr/bin/caramos-ota.customos-upstream"
        path.write_text("admin backup")
        self.assertNotEqual(self.run_script("preinst", "install", False).returncode, 0)
        self.assertEqual(path.read_text(), "admin backup")
        self.assertEqual(self.divert("--list").stdout, "")

    def test_abort_install_restores_partial_diversion(self):
        self.divert("--package", policy.PACKAGE, "--add", "--rename", "--divert",
                    "/usr/bin/caramos-ota.customos-upstream", "/usr/bin/caramos-ota")
        self.run_script("postrm", "abort-install")
        self.assertEqual((self.root / "usr/bin/caramos-ota").read_text(), "original:/usr/bin/caramos-ota")

    def test_wrapper_blocks_update_modes_without_importing_upstream(self):
        for name in policy.COMMANDS[:2]:
            for args in ([], ["--check"], ["--upgrade", "--yes"], ["--auto-upgrade"], ["--boot-update"]):
                result = subprocess.run([str(self.stage / "usr/bin" / name), *args], capture_output=True)
                self.assertEqual(result.returncode, 78)
                self.assertIn(b"Mint/Ubuntu", result.stderr)
        result = subprocess.run([str(self.stage / "usr/bin/caramos-ota-notifier"), "--autostart"], capture_output=True)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))

    def test_no_sources_or_settings_or_other_services_are_packaged(self):
        paths = [str(p.relative_to(self.stage)) for p in self.stage.rglob("*") if p.is_file()]
        self.assertFalse(any("sources.list" in p or "keyring" in p or "stats.conf" in p or "auto-update.conf" in p for p in paths))
        pin = (self.stage / "etc/apt/preferences.d/customos-update-isolation").read_text()
        self.assertIn("Package: caramos-ota caramos-app-center\n", pin)
        for path in self.stage.rglob("*.conf"):
            self.assertIn("ConditionPathExists=!/usr/share/customos-update-isolation/active", path.read_text())
        self.assertFalse(any("mintupdate" in p or "apt-daily" in p or "fcitx" in p or "driver" in p or "canon" in p for p in paths))

    def test_real_dpkg_unpack_configure_remove_and_purge_in_temporary_root(self):
        deb = self.base / "test.deb"
        subprocess.run(["dpkg-deb", "--root-owner-group", "--build", str(self.stage), str(deb)],
                       check=True, capture_output=True)
        def dpkg(*args):
            return subprocess.run(["dpkg", "--root", str(self.root), "--force-not-root",
                                   "--force-script-chrootless", "--force-depends", *args],
                                  check=True, capture_output=True, text=True)
        dpkg("--install", str(deb))
        self.assertEqual(subprocess.run([str(self.root / "usr/bin/caramos-ota"), "--check"],
                                       capture_output=True).returncode, 78)
        dpkg("--install", str(deb))
        dpkg("--remove", policy.PACKAGE)
        for path in policy.DIVERSION_PATHS:
            self.assertEqual((self.root / path.lstrip("/")).read_text(), "original:" + path)
        self.assertTrue((self.root / "etc/apt/preferences.d/customos-update-isolation").exists())
        dpkg("--purge", policy.PACKAGE)
        self.assertFalse((self.root / "etc/apt/preferences.d/customos-update-isolation").exists())
        self.assertEqual(self.divert("--list").stdout, "")

    def test_real_apt_candidate_policy_keeps_security_and_input_eligible(self):
        # No network or system cache: synthetic package lists/status under a temp root.
        (self.root / "etc/apt/preferences.d").mkdir(parents=True)
        pin = self.root / "etc/apt/preferences.d/customos-update-isolation"
        pin.write_text((self.stage / "etc/apt/preferences.d/customos-update-isolation").read_text())
        lists = self.root / "var/lib/apt/lists"
        lists.mkdir(parents=True)
        (self.root / "etc/apt/sources.list").write_text("deb [trusted=yes] https://fixture.invalid stable main\n")
        names = ("caramos-ota", "caramos-app-center", "openssl", "mintupdate", "fcitx5-lotus")
        (lists / "fixture.invalid_dists_stable_main_binary-amd64_Packages").write_text("".join(
            f"Package: {name}\nVersion: 2.0\nArchitecture: amd64\nDescription: fixture\n\n" for name in names))
        (self.root / "var/lib/dpkg/status").write_text("".join(
            f"Package: {name}\nStatus: install ok installed\nArchitecture: amd64\nVersion: 1.0\nDescription: fixture\n\n" for name in names))
        for name in names:
            result = subprocess.run(["apt-cache", "-o", f"Dir={self.root}", "-o", f"Dir::State::status={self.root}/var/lib/dpkg/status",
                                     "-o", "Dir::Cache::pkgcache=", "-o", "Dir::Cache::srcpkgcache=",
                                     "policy", name], capture_output=True, text=True, check=True)
            expected = "(none)" if name in names[:2] else "2.0"
            self.assertIn("Candidate: " + expected, result.stdout, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
