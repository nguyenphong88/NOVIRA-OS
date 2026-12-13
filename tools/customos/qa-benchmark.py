"""Read-only guest measurements. Run after a documented warm-up/workload."""
import argparse
import json
from pathlib import Path
import platform
import subprocess
import time

p = argparse.ArgumentParser()
p.add_argument('--workload', required=True)
p.add_argument('--samples', type=int, default=10)
a = p.parse_args()
if not 2 <= a.samples <= 30:
    p.error('samples must be 2..30')
def memory():
    return {line.split(':')[0]: int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines()}
def cpu():
    return list(map(int, Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
start = time.time()
previous = cpu()
samples = []
for _ in range(a.samples):
    time.sleep(1)
    current = cpu()
    delta = [x-y for x,y in zip(current, previous)]
    total = sum(delta)
    mem = memory()
    samples.append({'epoch': time.time(), 'mem_kib': {k: mem[k] for k in ('MemTotal','MemAvailable','MemFree','Cached','SwapTotal','SwapFree')},
        'cpu_busy_pct': 100*(total-delta[3]-delta[4])/total if total else None,
        'cpu_iowait_pct': 100*delta[4]/total if total else None})
    previous = current
try:
    zram = subprocess.run(['zramctl','--json'], capture_output=True, text=True, timeout=5)
    zram_data = json.loads(zram.stdout) if zram.returncode == 0 else {'error': zram.stderr.strip()}
except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
    zram_data = {'error': str(exc)}
if 'error' in zram_data:
    # Noble's zramctl may lack JSON support. Preserve its diagnostic, read kernel counters.
    zram_data['sysfs'] = {}
    for device in Path('/sys/block').glob('zram[0-9]*'):
        try:
            original, compressed, allocated = map(int, (device / 'mm_stat').read_text().split()[:3])
            zram_data['sysfs'][device.name] = dict(
                capacity_bytes=int((device / 'disksize').read_text()), original_bytes=original,
                compressed_bytes=compressed, allocated_bytes=allocated)
        except (OSError, ValueError) as exc:
            zram_data['sysfs'][device.name] = {'error': str(exc)}
result = {'workload': a.workload, 'kernel': platform.release(), 'machine': platform.machine(),
    'hostname': platform.node(), 'start_epoch': start, 'end_epoch': time.time(),
    'cpuinfo': Path('/proc/cpuinfo').read_text(), 'swaps': Path('/proc/swaps').read_text(),
    'zram': zram_data, 'samples': samples,
    'note': 'Guest measurements; record VM accelerator/resources and warm-up separately. Not physical-hardware acceptance.'}
print('BENCHMARK_JSON_BEGIN')
print(json.dumps(result, ensure_ascii=False))
print('BENCHMARK_JSON_END')
