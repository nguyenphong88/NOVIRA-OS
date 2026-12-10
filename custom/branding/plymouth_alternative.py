"""Manage only CustomOS's Plymouth alternative, retaining the administrator's selection."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

GROUP='default.plymouth'
LINK='/usr/share/plymouth/themes/default.plymouth'
OWN='/usr/share/plymouth/themes/customos/customos.plymouth'
REVIEWED='/usr/share/plymouth/themes/caramos/caramos.plymouth'

def manage(action,root=None):
    root=Path(root or os.environ.get('DPKG_ROOT') or '/').resolve(strict=True)
    directory=root/'var/lib/customos-branding-runtime'
    state_path=directory/'plymouth-alternative.json'
    if directory.is_symlink() or state_path.is_symlink(): raise RuntimeError('Refusing symlinked alternative state')
    if directory.exists() and (directory.stat().st_uid!=os.geteuid() or directory.stat().st_mode & 0o022): raise RuntimeError('Untrusted alternative state directory')
    command=['/usr/bin/update-alternatives']+(['--root',str(root)] if root!=Path('/') else [])
    def run(*args):
        return subprocess.run(command+list(args),check=True,capture_output=True,text=True).stdout
    def query():
        text=run('--query',GROUP)
        fields={}
        alternatives=[]
        priorities=[]
        last=None
        for line in text.splitlines():
            if line.startswith('Alternative: '):
                last=line.split(': ',1)[1]; alternatives.append(last)
            elif line.startswith('Priority: ') and last!=OWN: priorities.append(int(line.split(': ',1)[1]))
            elif line.startswith(('Status: ','Value: ')):
                key,value=line.split(': ',1); fields[key]=value
        if fields.get('Status') not in ('auto','manual') or not fields.get('Value','').startswith('/'):
            raise RuntimeError('Unknown Plymouth alternative status')
        fields['other_priorities']=priorities
        return fields,alternatives
    def save(state):
        directory.mkdir(parents=True,exist_ok=True,mode=0o700)
        if directory.stat().st_uid!=os.geteuid() or directory.stat().st_mode & 0o022: raise RuntimeError('Untrusted alternative state directory')
        descriptor,temporary=tempfile.mkstemp(prefix='.plymouth-',dir=directory)
        try:
            with os.fdopen(descriptor,'w') as stream:
                json.dump(state,stream); stream.flush(); os.fsync(stream.fileno())
            os.replace(temporary,state_path)
        finally:
            if os.path.exists(temporary): os.unlink(temporary)
    current,alternatives=query()
    if state_path.exists():
        if state_path.stat().st_uid!=os.geteuid() or state_path.stat().st_mode & 0o022: raise RuntimeError('Untrusted alternative state file')
        state=json.loads(state_path.read_text())
        if state.get('version')!=1 or state.get('status') not in ('auto','manual') or not isinstance(state.get('value'),str) or not state['value'].startswith('/'):
            raise RuntimeError('Invalid alternative state')
    else:
        state={'version':1,'status':current['Status'],'value':current['Value'],'activated':False}
    if action=='configure':
        save(state)
        priority=max(-2147483648,min(10,min(current['other_priorities'],default=11)-1))
        run('--install',LINK,GROUP,OWN,str(priority))
        # A lower priority registration does not displace an unrelated automatic choice.
        # An administrator's manual foreign choice must also retain ownership.
        if current['Value'] in (REVIEWED,OWN):
            run('--set',GROUP,OWN)
            state['activated']=True
            save(state)
    elif action=='remove':
        selected=current['Value']==OWN
        if OWN in alternatives: run('--remove',GROUP,OWN)
        if selected and state.get('activated'):
            try: after,remaining=query()
            except subprocess.CalledProcessError: after,remaining=None,[]
            if state['status']=='auto' and after is not None: run('--auto',GROUP)
            elif state['value'] in remaining: run('--set',GROUP,state['value'])
            else:
                print('CustomOS: previous Plymouth choice is no longer registered; keeping current fallback',file=sys.stderr)
        if state_path.exists(): state_path.unlink()
        if directory.exists():
            try: directory.rmdir()
            except OSError: pass
    else: raise ValueError('Unsupported alternative action')

if __name__=='__main__':
    manage(sys.argv[1])
