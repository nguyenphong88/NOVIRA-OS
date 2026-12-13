"""Offline synthetic tests. Requires python-debian, like qa-usn.py."""
import bz2
from pathlib import Path
import runpy
import unittest


evaluate = runpy.run_path(str(Path(__file__).with_name('qa-usn.py')))['evaluate']


def feed():
    xml = ['<oval_definitions xmlns="urn:fixture"><definitions>']
    for number, level, channel in [(1, 'Medium', 'noble'), (2, 'High', 'esm-apps/noble')]:
        xml.append(f"""
        <definition id="oval:com.ubuntu.noble:def:{number}" class="patch">
          <metadata>
            <reference source="USN" ref_id="USN-{number}"/>
            <advisory><severity>{level}</severity><issued date="2025-01-01"/></advisory>
          </metadata>
          <criteria>
            <criterion test_ref="t{number}" comment="fixture source package in {channel}, fixed"/>
            <criterion test_ref="kernel"/>
          </criteria>
        </definition>""")
    xml.append("""
        </definitions>
        <dpkginfo_test id="t1"><object object_ref="o"/><state state_ref="s1"/></dpkginfo_test>
        <dpkginfo_test id="t2"><object object_ref="o"/><state state_ref="s2"/></dpkginfo_test>
        <dpkginfo_object id="o"><name var_ref="v"/></dpkginfo_object>
        <constant_variable id="v"><value>foo</value><value>bar</value></constant_variable>
        <dpkginfo_state id="s1"><evr operation="less than">1:3.9</evr></dpkginfo_state>
        <dpkginfo_state id="s2"><evr operation="less than">1:3.10</evr></dpkginfo_state>
        <variable_test id="kernel"><state state_ref="abi"/></variable_test>
        <variable_state id="abi" comment="'linux-hwe-6.14' kernel version">
            <value operation="less than">0:6.14.0-37</value>
        </variable_state>
        </oval_definitions>""")
    return bz2.compress(''.join(xml).encode())


class PatchTests(unittest.TestCase):
    def test_version_priority_and_channels(self):
        d = evaluate(feed(), b'foo:i386 1:3.9~rc1\nfoo:amd64 1:3.10\nbar 2:1.0\nother 2\n')
        self.assertEqual(d['coverage']['matched_without_hit'], 2)
        self.assertEqual(d['coverage']['candidates_by_highest_advisory'], {'High': 1})
        self.assertEqual(d['coverage']['candidates_by_channel_set'], {'esm-apps/noble,noble': 1})
        self.assertEqual(d['unmatched'], ['other'])
        self.assertEqual(d['candidates']['foo:i386']['review'],
                         [('1:3.9', 'USN-1'), ('1:3.10', 'USN-2')])
        self.assertEqual([s['channel'] for s in d['source_groups']], ['esm-apps/noble', 'noble'])
        self.assertEqual(d['source_groups'][0]['feed_source'], 'fixture')

    def test_kernel_not_a_package_pass(self):
        generic = 'linux-image-6.14.0-37-generic'
        installed = (generic + ' 6.14.0-37.37\nlinux-image-6.14.0-37-aws 1\n').encode()
        self.assertEqual(evaluate(feed(), installed)['kernel_images'][generic]['status'], 'unchecked')
        d = evaluate(feed(), installed + b'linux-image-generic-hwe-24.04 1\n')
        self.assertEqual(d['kernel_images'][generic]['status'], 'manual_review')
        self.assertEqual(d['kernel_images'][generic]['highest_feed_abi'], '0:6.14.0-37')
        self.assertEqual(d['kernel_images']['linux-image-6.14.0-37-aws']['status'], 'unchecked')
        self.assertEqual(d['coverage']['unmatched'], 3)

    def test_unknown_source_is_not_assigned_to_noble(self):
        data = bz2.compress(bz2.decompress(feed()).replace(b'fixture source', b'new wording'))
        d = evaluate(data, b'foo 1')
        self.assertEqual(d['source_groups'][0]['channel'], 'unknown')
        self.assertEqual(d['source_groups'][0]['highest_threshold'], '1:3.10')

    def test_reject_duplicate_empty_and_foreign(self):
        for versions in [b'foo 1\nfoo 2', b'']:
            with self.assertRaises(ValueError):
                evaluate(feed(), versions)
        with self.assertRaises(ValueError):
            evaluate(bz2.compress(bz2.decompress(feed()).replace(b'noble:', b'jammy:')), b'foo 1')


if __name__ == '__main__':
    unittest.main()
