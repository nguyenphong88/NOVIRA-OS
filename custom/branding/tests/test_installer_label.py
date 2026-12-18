"""Adapt upstream label-hook stand-ins: no real disks, root or mount changes."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE=Path(__file__).parents[1]
sys.path.insert(0,str(BASE))
import build_runtime as m
from generate import read_brand

UPSTREAM=Path(os.environ['CUSTOMOS_BRANDING_UPSTREAM'])
SOURCE=Path(os.environ['CUSTOMOS_BRANDING_ROOTFS'])
spec=importlib.util.spec_from_file_location('upstream_label',UPSTREAM/'packages/caramos-ota/tests/test_iso_root_label.py')
upstream=importlib.util.module_from_spec(spec); spec.loader.exec_module(upstream)

class CustomLabelTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.work=Path(self.temp.name); self.bin=self.work/'bin'; self.bin.mkdir()
        self.state=self.work/'state'; self.state.mkdir()
        self.hook=self.work/'50caramos_root_label'
        self.hook.write_text(m.label_hook(read_brand(BASE/'brand.json'),SOURCE))
        stubs=dict(upstream.STUBS)
        stubs['blkid']='case "$*" in\n  *"-s TYPE"*) echo "${T_FSTYPE:-}" ;;\n  *"-s LABEL"*) cat "$T_STATE/fslabel" 2>/dev/null || echo "${T_LABEL:-}" ;;\nesac\n'
        # Match actual sfdisk --no-tell-kernel behavior: lsblk can keep the old
        # GPT name throughout installer hooks even after the disk label changed.
        stubs['e2label']='printf %s "$2" > "$T_STATE/fslabel"\necho "e2label $*" >> "$T_LOG"\n'
        stubs['sfdisk']='for last; do :; done\nprintf %s "$last" > "$T_STATE/partlabel"\necho "sfdisk $*" >> "$T_LOG"\n'
        stubs['sfdisk'] += 'echo "PARTITION name changed."\n'
        for name,body in stubs.items():
            path=self.bin/name; path.write_text('#!/bin/sh\n'+body); path.chmod(0o755)
    def run_hooks(self,**scenario):
        target=self.work/'target'; hooks=target/'usr/lib/ubiquity/target-config'; hooks.mkdir(parents=True)
        for name in ('50caramos_root_label','50caramos_root_label.customos-upstream'): (hooks/name).write_text('copied hook')
        log=self.work/'commands.log'; log.write_text('')
        env={'PATH':str(self.bin)+':/usr/bin:/bin','CARAMOS_TARGET':str(target),'T_LOG':str(log),'T_STATE':str(self.state),**{'T_'+key.upper():value for key,value in scenario.items()}}
        # DPKG diversion leaves exactly one executable hook with no dot in its
        # name. The preserved .customos-upstream file is not an Ubiquity hook.
        shadow=self.work/'50caramos_root_label.customos-upstream'
        shadow.write_bytes((SOURCE/'usr/lib/ubiquity/target-config/50caramos_root_label').read_bytes())
        self.hook.chmod(0o755); shadow.chmod(0o755)
        active=[p for p in self.work.glob('*root_label*') if p.is_file() and '.' not in p.name]
        self.assertEqual(active,[self.hook])
        for hook in active:
            result=subprocess.run(['sh',str(hook)],env=env,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stdout, '', 'unexpected output on the debconf channel')
        self.assertFalse((hooks/'50caramos_root_label').exists()); self.assertFalse((hooks/'50caramos_root_label.customos-upstream').exists())
        return log.read_text().splitlines()
    def test_single_active_adapter_preserves_brand_with_stale_kernel_gpt_cache(self):
        self.assertEqual(self.run_hooks(src='/dev/vda2',fstype='ext4',type='part',pttype='gpt',pkname='vda',partn='2'),
                         ['e2label /dev/vda2 NOVIRA',upstream.SFDISK+' /dev/vda 2 NOVIRA'])
    def test_user_labels_preserved(self):
        self.assertEqual(self.run_hooks(src='/dev/vda2',fstype='ext4',label='MyRoot',type='part',pttype='gpt',partlabel='my-part',pkname='vda',partn='2'),[])
    def test_user_filesystem_label_preserved_but_empty_partition_named(self):
        self.assertEqual(self.run_hooks(src='/dev/vda2',fstype='ext4',label='MyRoot',type='part',pttype='gpt',pkname='vda',partn='2'),[upstream.SFDISK+' /dev/vda 2 NOVIRA'])
    def test_mbr_and_lvm_do_not_change_partition_tables(self):
        self.assertEqual(self.run_hooks(src='/dev/vda2',fstype='ext4',type='part',pttype='dos'),['e2label /dev/vda2 NOVIRA'])
    def test_no_mounted_target_no_writes(self): self.assertEqual(self.run_hooks(),[])
    def test_unknown_source_or_oversized_label_refused(self):
        brand=read_brand(BASE/'brand.json'); brand['product_name']='X'*17
        with self.assertRaisesRegex(ValueError,'16 UTF-8'): m.label_hook(brand,SOURCE)
        with self.assertRaisesRegex(ValueError,'Unknown inherited'): m.label_hook(read_brand(BASE/'brand.json'),self.work)

if __name__=='__main__': unittest.main()
