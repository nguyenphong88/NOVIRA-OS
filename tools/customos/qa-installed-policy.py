"""Read-only policy smoke checks on the disposable integration guest."""
from pathlib import Path
import subprocess

for command in (['caramos-ota', 'check'], ['caramos-ota-update']):
    result = subprocess.run(command, capture_output=True, text=True, timeout=10)
    print('ENTRYPOINT', command[0], 'EXIT', result.returncode)
    print(result.stderr.strip())
    assert result.returncode == 78
result = subprocess.run(['apt-cache', 'policy', 'caramos-ota', 'caramos-app-center', 'openssl', 'mintupdate', 'fcitx5-lotus'], capture_output=True, text=True, timeout=20)
print(result.stdout)
assert result.returncode == 0
for path in ('/etc/dconf/profile/user', '/etc/apt/preferences.d/customos-update-isolation'):
    print('POLICY', path, Path(path).read_text())
print('POLICY_SMOKE_COMPLETE')
