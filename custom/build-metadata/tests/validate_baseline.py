"""Read the preserved baseline; write evidence only into the validation directory."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil

spec = importlib.util.spec_from_file_location('manifest', Path(__file__).parents[1] / 'manifest.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
base = Path('/home/builder/customos-metadata-validation')
root = Path('/home/builder/src/CaramOS/build/squashfs')
original_casper = Path('/home/builder/src/CaramOS/build/custom/casper')
output = base / 'baseline-casper'
output.mkdir(exist_ok=True)
remove = original_casper / 'filesystem.manifest-remove'
shutil.copyfile(remove, output / remove.name)
paths = [root / 'var/lib/dpkg/status', remove, original_casper / 'filesystem.manifest']
before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
first = m.regenerate(root, output)
second = m.regenerate(root, output)
assert first == second
# Independently parse the final database instead of using dpkg-query output.
installed = {}
for stanza in paths[0].read_text().split('\n\n'):
    fields = {}
    for line in stanza.splitlines():
        if line and not line[0].isspace() and ': ' in line:
            key, value = line.split(': ', 1)
            fields[key] = value
    if fields.get('Status', '').split()[-1:] != ['installed']:
        continue
    name = fields['Package']
    if fields.get('Multi-Arch') == 'same':
        name += ':' + fields['Architecture']
    installed[name] = fields['Version']
generated = dict(line.split(' ', 1) for line in (output / 'filesystem.manifest').read_text().splitlines())
assert generated == installed, 'Independent status inventory differs'
assert not (output / 'filesystem.manifest-desktop').exists()
assert not (output / 'filesystem.manifest-minimal-remove').exists()
assert remove.read_bytes() == (output / remove.name).read_bytes()
after = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
assert before == after, 'Baseline input mutated'
report = {**first, 'repeat_deterministic': True, 'independent_status_map_equal': True,
          'baseline_input_hashes_unchanged': after, 'output': str(output),
          'libreoffice_installed': sorted(k for k in installed if k.startswith('libreoffice'))}
(base / 'baseline-validation.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
