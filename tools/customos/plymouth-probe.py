"""Create a diskless Plymouth QA initrd from verified project inputs, Python 3.14."""
from pathlib import Path
import hashlib
import io
import tarfile
import sys

qa=Path(__file__).resolve().parents[2]/'artifacts/qa'
boot=qa/'customos-boot-inputs/a0564681996ba650'


def verified(path,digest):
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=digest:
        raise ValueError(path)
    return data


def record(name,data,mode=0o100644):
    key=name.encode()+b'\0'
    fields=[1,mode,0,0,1,0,len(data),0,0,0,0,len(key),0]
    header=b'070701'+''.join(f'{v:08x}' for v in fields).encode()+key
    return header+b'\0'*(-len(header)%4)+data+b'\0'*(-len(data)%4)


init=b"""#!/bin/sh
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
mkdir -p /dev /proc /sys /run
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t tmpfs tmpfs /run
exec >/dev/ttyS0 2>&1
echo NOVIRA_PROBE
/usr/lib/systemd/systemd-udevd --daemon
modprobe bochs
udevadm trigger --action=add --subsystem-match=drm
udevadm trigger --action=add --subsystem-match=graphics
udevadm settle --timeout=5
sleep 1
cat /proc/fb
ls /dev/dri
mkdir -p /run/plymouth
plymouthd --mode=boot --debug-file=/run/probe.log --tty=/dev/tty1
plymouth show-splash
echo SHOW_RC=$?
sleep 15
tail -25 /run/probe.log
grep -iE 'error|script.so|failed to parse' /run/probe.log | tail -15
for p in /proc/[0-9]*/status; do
 if grep -q plymouthd "$p"; then grep -E 'VmRSS|VmHWM' "$p"; fi
done
sleep 90
plymouth display-message --text="NOVIRA QA"
sleep 10
plymouth quit
poweroff -f
while true; do sleep 1; done
"""
verified(boot/'vmlinuz','39cc3d97d415d99523754af0203f3951fa3bfdace5f3387926ccf2a7fd4fc8f0')
base=verified(boot/'initrd.lz','c65aa7422f86353d582e956f69f31c45edded339a77310bfd26a16f5162a53fb')
plugin=verified(qa/'novira-script.so','5a50297e6acccd3770e6c6e86843bc7181e2b5afc2cf459925a394e117681e28')
pkg=Path(sys.argv[1])
deb=verified(pkg,sys.argv[2])
if not deb.startswith(b'!<arch>\n'):
    raise ValueError('Expected DEB')
offset=8
while offset<len(deb):
    size=int(deb[offset+48:offset+58])
    if deb[offset:].startswith(b'data.tar'):
        break
    offset+=60+size+size%2
theme='usr/share/plymouth/themes/novira'
extra=bytearray(record('probe',init,0o100755))
extra+=record('usr/lib/x86_64-linux-gnu/plymouth/script.so',plugin,0o100755)
extra+=record(theme,b'',0o40755)
with tarfile.open(fileobj=io.BytesIO(deb[offset+60:offset+60+size])) as tar:
    files={x.name.removeprefix('./'):tar.extractfile(x).read() for x in tar if x.isfile() and x.name.startswith('./'+theme+'/')}
if sum(n.endswith('.png') for n in files)!=365:
    raise ValueError('Missing theme assets')
for name,data in files.items():
    if '..' in name.split('/'):
        raise ValueError(name)
    extra+=record(name,data)
extra+=record('usr/share/plymouth/themes/customos/customos.plymouth',files[theme+'/novira.plymouth'])
extra+=record('TRAILER!!!',b'',0)
tag=sys.argv[3] if len(sys.argv)>3 else sys.argv[2][:8]
if not tag.isalnum():
    raise ValueError('Require a fresh alphanumeric probe ID')
with (qa/('probe-'+tag+'.initrd')).open('xb') as out:
    out.write(base+b'\0'*(-len(base)%4))
    out.write(extra)
