from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parents[1] / "packages/caramos-ota/etc/apt/sources.list.d/caramos-ppa.sources"
PPA = "https://ppa.launchpadcontent.net/vietnamlinuxfamily/caram-os/ubuntu"
BASE = """deb https://packages.linuxmint.com zena main
deb https://security.ubuntu.com/ubuntu noble-security main
deb [arch=amd64] https://fcitx5-lotus.pages.dev noble main
deb https://admin.invalid/private noble main
"""


class Check(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.apt = self.root / "etc/apt"
        self.parts = self.apt / "sources.list.d"
        self.parts.mkdir(parents=True)
        (self.apt / "sources.list").write_text(BASE, encoding="utf-8")

    def verify(self, code):
        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        result = subprocess.run([sys.executable, "-I", HERE / "check.py", self.root],
                                capture_output=True, text=True)
        self.assertEqual(before, snapshot())
        self.assertEqual(result.stderr, "")
        self.assertIn("NOV-001", result.stdout)
        self.assertNotIn("private", result.stdout)
        self.assertEqual(result.returncode, code, result.stdout)

    def test_package_reintroduced_after_upgrade(self):
        (self.apt / "preferences").write_text(
            "Package: caramos-ota caramos-app-center\nPin: version *\nPin-Priority: -1\n")
        self.verify(0)
        (self.parts / PACKAGE.name).write_bytes(PACKAGE.read_bytes())
        self.verify(1)

    def test_deb822(self):
        file = self.parts / "other.sources"
        disabled = PACKAGE.read_text().rstrip() + "\nEnabled: no\n\n"
        file.write_text(disabled)
        self.verify(0)
        file.write_text(disabled + "Types: deb-src\nURIs: https://example.invalid\n "
                        + PPA + "/\nSuites: noble\nComponents: main\n")
        self.verify(1)

    def test_legacy(self):
        (self.parts / "old.list.save").write_text("deb " + PPA + " noble main")
        (self.apt / "sources.list").write_text(BASE + "# deb " + PPA + " noble main\n"
                                             + "deb " + PPA.replace("caram-os", "caram-os-other")
                                             + " noble main\n")
        self.verify(0)
        (self.parts / "renamed.list").write_text("deb-src [arch=amd64] "
            + PPA.replace("launchpadcontent", "launchpad") + " noble main")
        self.verify(1)
        (self.apt / "sources.list").write_text("deb " + PPA + " noble main")
        (self.parts / "renamed.list").write_text("")
        self.verify(1)

    def test_inconclusive(self):
        (self.parts / "bad.sources").write_text("Types: deb\n")
        self.verify(2)
        (self.parts / "bad.sources").write_text("")
        (self.apt / "sources.list").write_text("")
        self.verify(2)


if __name__ == "__main__":
    unittest.main()
