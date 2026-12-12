"""Read Ubuntu newc initrd members without writing any archive paths (Python 3.14)."""
import hashlib
from pathlib import Path
import sys
from compression import zstd


def members(data):
    i=0
    while i<len(data):
        if data[i]==0:
            i+=1
            continue
        if data.startswith(bytes.fromhex('28b52ffd'),i):
            decoder=zstd.ZstdDecompressor()
            block=decoder.decompress(data[i:])
            if not decoder.eof:
                raise ValueError('Truncated zstd frame')
            yield from members(block)
            i=len(data)-len(decoder.unused_data)
            continue
        if not data.startswith(b'070701',i):
            raise ValueError(f'Unknown initrd format at {i}')
        size=int(data[i+54:i+62],16)
        n=int(data[i+94:i+102],16)
        start=(i+110+n+3)&~3
        if n<1 or start+size>len(data) or data[i+109+n]!=0:
            raise ValueError('Truncated newc entry')
        name=data[i+110:i+109+n].decode().removeprefix('./')
        yield name,data[start:start+size]
        i=(start+size+3)&~3


if __name__=='__main__':
    path=Path(sys.argv[1])
    data=path.read_bytes()
    print('initrd',hashlib.sha256(data).hexdigest())
    hooks=('25disable_cdrom.mount','99casperboot')
    files={name:body for name,body in members(data) if name.startswith(('scripts/casper-bottom/','usr/share/plymouth/themes/'))}
    for hook in hooks:
        name='scripts/casper-bottom/'+hook
        body=files[name]
        print(name,hashlib.sha256(body).hexdigest())
        if len(sys.argv)>2 and body!=(Path(sys.argv[2])/hook).read_bytes():
            raise ValueError('Hook differs from reference '+name)
        if hook.encode() not in files['scripts/casper-bottom/ORDER']:
            raise ValueError('Hook missing from ORDER '+name)
    print('NOVIRA PNG count',sum(n.startswith('usr/share/plymouth/themes/novira/') and n.endswith('.png') for n in files))
