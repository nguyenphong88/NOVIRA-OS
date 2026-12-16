import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage_labels as labels


class OfflineLabels(unittest.TestCase):
    def test_stage_twice_preserve_unknown_inputs(self):
        source = Path(os.environ['CUSTOMOS_TEST_ROOTFS'])
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            report = root/labels.REPORT
            report.parent.mkdir(parents=True)
            report.write_bytes(b'local')
            with self.assertRaises(ValueError):
                labels.stage(root)
            self.assertEqual(report.read_bytes(), b'local')
            shutil.copyfile(source/labels.REPORT, report)
            labels.stage(root)
            labels.stage(root)
            self.assertIn(b'distribution = "NOVIRA"', report.read_bytes())
