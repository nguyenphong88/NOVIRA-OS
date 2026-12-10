import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).parents[1]))
import plymouth_alternative as m

class AlternativeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        for name in (m.REVIEWED,m.OWN,'/usr/share/plymouth/themes/admin/admin.plymouth'):
            path=self.root/name.lstrip('/'); path.parent.mkdir(parents=True,exist_ok=True); path.write_text('theme')
        self.run_alt('--install',m.LINK,m.GROUP,m.REVIEWED,'300')
    def run_alt(self,*args):
        return subprocess.run(['update-alternatives','--root',str(self.root),*args],check=True,capture_output=True,text=True).stdout
    def query(self): return self.run_alt('--query',m.GROUP)
    def test_auto_restored_after_configure_reconfigure_remove(self):
        m.manage('configure',self.root); self.assertIn('Value: '+m.OWN,self.query())
        m.manage('configure',self.root)
        m.manage('remove',self.root)
        self.assertIn('Status: auto',self.query()); self.assertIn('Value: '+m.REVIEWED,self.query())
        self.assertNotIn('Alternative: '+m.OWN,self.query())
    def test_manual_reviewed_selection_restored(self):
        self.run_alt('--set',m.GROUP,m.REVIEWED)
        m.manage('configure',self.root); m.manage('remove',self.root)
        self.assertIn('Status: manual',self.query()); self.assertIn('Value: '+m.REVIEWED,self.query())
    def test_foreign_auto_and_manual_selection_preserved(self):
        foreign='/usr/share/plymouth/themes/admin/admin.plymouth'
        self.run_alt('--remove',m.GROUP,m.REVIEWED)
        self.run_alt('--install',m.LINK,m.GROUP,foreign,'-100')
        m.manage('configure',self.root)
        self.assertIn('Status: auto',self.query()); self.assertIn('Value: '+foreign,self.query())
        self.run_alt('--set',m.GROUP,foreign)
        m.manage('configure',self.root); m.manage('remove',self.root)
        self.assertIn('Status: manual',self.query()); self.assertIn('Value: '+foreign,self.query())
    def test_admin_change_after_activation_not_rolled_back(self):
        foreign='/usr/share/plymouth/themes/admin/admin.plymouth'
        m.manage('configure',self.root)
        self.run_alt('--install',m.LINK,m.GROUP,foreign,'200'); self.run_alt('--set',m.GROUP,foreign)
        m.manage('configure',self.root); m.manage('remove',self.root)
        self.assertIn('Value: '+foreign,self.query()); self.assertIn('Status: manual',self.query())

if __name__=='__main__': unittest.main()
