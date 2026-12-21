"""Pinned, user-supplied files. Never search a Windows partition or fetch DLLs."""
import hashlib
import os
from pathlib import Path
import stat

import bridge_policy
import office_bundle as office
import runtime_fetch

MSXML = office.FilePin('msxml3.dll', 1236992, 'd49c3b4b2ff0455a434b352de37070b6e13b5c5557cc688e6e46eec404840abe')
RESOURCE = office.FilePin('msxml3r.dll', 2560, 'c14d25366d925f024cfafaa691ef6849906f2a618f8c310f7386d78711a90847')
OLE = office.FilePin('oleaut32.dll', 571904, '045887f7424a0fae471bd285ed7a3507efdcef986313651e462323ace3312173')
XML_FILES = (MSXML, RESOURCE)
# Created by wineboot in a clean WineHQ Devel 11.7 x86 environment. This is
# Wine's browser plugin. The separate Gecko engine still requires its pinned MSI.
WINE_PLUGIN = office.FilePin('npmshtml.dll', 75437,
                             '7ab2884c9d60e2c47dbe710a2f5e86798953ea07883bca8172b11508554c3301')
HTML_FILES = (
    office.FilePin('mshtml.dll', 25134360, '16e738a50a992a9df034b98b0dce34f203918d17a869bace63a34638226852fb'),
    office.FilePin('regsvr32.exe', 231400, '8f5f91bee9646ed3f668929fcd73e2c2c84172861434350bfe301a79db89341e'),
)
HTML_KEY = (rb'[Software\\Classes\\Wow6432Node\\CLSID\\'
            rb'{25336920-03F9-11CF-8FD0-00AA00686F13}\\InprocServer32]')
REGISTRIES = ('system.reg', 'user.reg', 'userdef.reg')


def _registry(prefix, name):
    if prefix.name != office.ITAX.sha256 or name not in REGISTRIES:
        raise ValueError('Sai môi trường iTaxViewer.')
    path = prefix / name
    st = path.lstat()
    if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or path.resolve(strict=True) != path
            or not 0 < st.st_size <= 32 * 1024**2
            or (os.name == 'posix' and (st.st_uid != os.getuid() or st.st_mode & 0o022))):
        raise ValueError('Không thể kiểm tra registry riêng của iTaxViewer.')
    flags = getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    with open(path, 'rb', opener=lambda p, f: os.open(p, f | flags)) as src:
        if not os.path.samestat(os.fstat(src.fileno()), st):
            raise ValueError('Registry đã đổi.')
        raw = src.read(st.st_size + 1)
        if (len(raw) != st.st_size or not raw.startswith(b'WINE REGISTRY Version 2\n')
                or office.file_identity(path.lstat()) != office.file_identity(st)):
            raise ValueError('Registry không đúng định dạng hoặc đã đổi.')
        return raw


def html32_ready(prefix):
    """Accept only the two Wine 11.7 states actually observed for HTMLDocument x86."""
    count = 0
    values = []
    active = False
    for line in _registry(prefix, 'system.reg').splitlines():
        if line.startswith(b'['):
            active = line.partition(b']')[0].lower() == HTML_KEY[:-1].lower() and b']' in line
            count += active
        elif active and line.startswith(b'@='):
            values.append(line.lower())
    if count == 1:
        if values == [rb'@="c:\\windows\\syswow64\\mshtml.dll"']:
            return True
        if values == [rb'@="c:\\windows\\system32\\mshtml.dll"']:
            return False
    raise ValueError('Cấu hình HTML 32-bit khác hai bản Wine đã kiểm tra. Không tự sửa.')


def backup_html_registry(prefix):
    """Called with the app stopped and the Bridge lock held. No implicit retry or restore."""
    target = prefix.with_suffix('.before-html32')
    if os.path.lexists(target):
        raise ValueError('Đã có bản sao .before-html32. Giữ nguyên để kiểm tra lần sửa trước.')
    target.mkdir(mode=0o700)
    for name in REGISTRIES:
        data = _registry(prefix, name)
        with open(target / name, 'xb', opener=lambda p, f: os.open(p, f, 0o600)) as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
    if os.name == 'posix':
        for folder in (target, target.parent):
            fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    for name in REGISTRIES:
        data = _registry(prefix, name)
        office.check_file(target, office.FilePin(name, len(data), hashlib.sha256(data).hexdigest()))


def trusted_html_source(path):
    return all(p.stat().st_uid == 0 and not p.stat().st_mode & 0o022 for p in (path, *path.parents))


def html32_command(prefix, args, engine):
    """Use only Wine's own 32-bit registration tool and library, never arbitrary DLLs."""
    result = list(bridge_policy.guard_offline(args))
    if (not xml_enabled(prefix) or result.count('--bind') != 1
            or result[result.index('--bind')+1:result.index('--bind')+3] != [str(prefix), '/home/user/prefix']
            or '--chdir' in result or result.count('WINEDLLOVERRIDES') != 1):
        raise ValueError('Sai môi trường đăng ký HTML.')
    office.check_file(prefix, runtime_fetch.XUL)
    engine32 = engine / 'lib/wine/i386-windows'
    for pin in HTML_FILES:
        if not trusted_html_source(engine32 / pin.name):
            raise ValueError('Quyền tệp Wine không an toàn.')
        office.check_file(engine32, pin)
        office.check_file(prefix / 'drive_c/windows/syswow64', pin)
        result += ['--ro-bind', str(engine32 / pin.name), '/home/user/prefix/drive_c/windows/syswow64/' + pin.name]
    result[result.index('WINEDLLOVERRIDES')+1] = 'winemenubuilder.exe=d;mscoree=d;mshtml,regsvr32.exe=b'
    return result + ['--unsetenv', 'DISPLAY', '--chdir', '/home/user/prefix/drive_c/windows/syswow64']


def check_gecko_slot(prefix, engine):
    """Called only under the fresh iTaxViewer lock, immediately before the MSI."""
    root = prefix / 'drive_c/windows/syswow64/gecko'
    if prefix.name != office.ITAX.sha256 or root.resolve() != root:
        raise ValueError('Sai đường dẫn Gecko của iTaxViewer.')
    try:
        root.lstat()
    except FileNotFoundError:
        return
    try:
        for folder, only in ((root, 'plugin'), (root / 'plugin', WINE_PLUGIN.name)):
            info = folder.lstat()
            if (not stat.S_ISDIR(info.st_mode) or folder.resolve(strict=True) != folder
                    or (os.name == 'posix' and (info.st_uid != os.getuid() or info.st_mode & 0o022))):
                raise ValueError
            entries = folder.iterdir()
            if next(entries, None) != folder / only or next(entries, None) is not None:
                raise ValueError
        target = root / 'plugin' / WINE_PLUGIN.name
        info = target.lstat()
        if info.st_nlink != 1 or (os.name == 'posix' and (info.st_uid != os.getuid() or info.st_mode & 0o022)):
            raise ValueError
        office.check_file(engine / 'lib/wine/i386-windows', WINE_PLUGIN)
        office.check_file(target.parent, WINE_PLUGIN)
    except (ValueError, OSError, RuntimeError) as exc:
        raise ValueError('Gecko có tệp khác bản Wine 11.7 đã kiểm tra. Giữ nguyên dữ liệu, chưa cài.') from exc


def validate_local(key, source, dest=None):
    """UltraViewer remains inspection-only. No service or registration actions."""
    if key == office.ITAX.sha256:
        pins = XML_FILES
    elif key == office.ULTRA.sha256 and dest is None:
        pins = (OLE,)
    else:
        raise ValueError('Chưa duyệt thư viện này cho ứng dụng.')
    for pin in pins:
        if dest is None:
            office.check_file(source, pin)
        else:
            with open(dest / pin.name, 'xb', opener=lambda p, f: os.open(p, f, 0o600)) as out:
                office.check_file(source, pin, out)


def private_xml(prefix):
    if prefix.name != office.ITAX.sha256:
        raise ValueError('Sai môi trường XML.')
    return prefix.with_suffix('.xml117')


def xml_enabled(prefix):
    if prefix.name != office.ITAX.sha256:
        return False
    folder = private_xml(prefix)
    if not os.path.lexists(folder):
        return False
    info = folder.lstat()
    if (not stat.S_ISDIR(info.st_mode) or folder.resolve(strict=True) != folder
            or (os.name == 'posix' and (info.st_uid != os.getuid() or info.st_mode & 0o077))):
        raise ValueError('Thư mục XML riêng không an toàn.')
    validate_local(prefix.name, folder)
    return True


def xml_command(prefix, args, engine):
    """Map exactly three x86 paths and a read-only short alias only for the Java launcher."""
    result = list(bridge_policy.guard_offline(args))
    app = Path(office.ITAX_MAIN).parent
    guest = '/home/user/prefix/drive_c/'
    if (not xml_enabled(prefix) or result.count('--bind') != 1
            or result[result.index('--bind') + 1:result.index('--bind') + 3] != [str(prefix), '/home/user/prefix']
            or result.count('WINEDLLOVERRIDES') != 1 or result.count('--chdir') != 1
            or result[-2:] != ['--chdir', guest + app.as_posix()]):
        raise ValueError('Cấu hình iTaxViewer không hợp lệ.')
    idx = result.index('WINEDLLOVERRIDES') + 1
    if result[idx] != 'winemenubuilder.exe=d;mscoree,mshtml=d':
        raise ValueError('Cấu hình thư viện XML đã thay đổi.')
    result[idx] = 'winemenubuilder.exe=d;mscoree=d;mshtml=b;msxml3=n;msxml=n'
    drive = prefix / 'drive_c'
    office.check_itax_java(drive / app)
    office.check_file(prefix, runtime_fetch.XUL)
    # Never cover existing user files, follow links or replace the original Wine DLLs.
    alias = drive / 'Tax'
    if os.path.lexists(alias) and (alias.resolve(strict=True) != alias or not alias.is_dir() or any(alias.iterdir())):
        raise ValueError('C:\\Tax đã có dữ liệu. Giữ nguyên và dừng.')
    folder = private_xml(prefix)
    mounts = ['--ro-bind', str(drive / app), guest + 'Tax']
    for name, source in (('msxml.dll', MSXML), (MSXML.name, MSXML), (RESOURCE.name, RESOURCE)):
        relative = 'windows/syswow64/' + name
        if source == RESOURCE:
            target = drive / relative
            if os.path.lexists(target):
                info = target.lstat()
                if (target.resolve(strict=True) != target or not stat.S_ISREG(info.st_mode)
                        or info.st_nlink != 1 or info.st_size):
                    raise ValueError('Đã có tệp tài nguyên XML. Giữ nguyên dữ liệu.')
        else:
            original = engine / 'lib/wine/i386-windows' / name
            if original.resolve(strict=True) != original or not original.is_file():
                raise ValueError('Thiếu thư viện gốc Wine.')
            with original.open('rb') as stream:
                digest = hashlib.file_digest(stream, 'sha256').hexdigest()
            office.check_file(drive, office.FilePin(relative, original.stat().st_size, digest))
        mounts.extend(['--ro-bind', str(folder / source.name), guest + relative])
    return bridge_policy.guard_offline(result[:-2] + mounts + ['--chdir', guest + 'Tax'])


def export_info(source, path):
    drive = source / 'drive_c'
    if (source.name != office.MSI.sha256 or path.parent != drive or path.suffix.lower() != '.xml'
            or not path.name.isprintable() or len(path.name) > 180 or any(ch in path.name for ch in '\\:*?"<>|')
            or path.resolve(strict=True) != path):
        raise ValueError('Chỉ chọn XML đã kết xuất ở gốc ổ C của HTKK.')
    st = path.lstat()
    if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or not 1 <= st.st_size <= 1024 ** 2
            or (os.name == 'posix' and st.st_uid != os.getuid())):
        raise ValueError('Cần tệp XML riêng, tối đa 1 MiB.')
    return office.file_identity(st)


def export_choices(source):
    """Called on explicit request under the HTKK lock. No recursion or file contents."""
    drive = source / 'drive_c'
    if source.name != office.MSI.sha256 or drive.resolve(strict=True) != drive:
        raise ValueError('Sai môi trường HTKK.')
    found = {}
    for i, path in enumerate(drive.iterdir()):
        if i >= 2048:
            raise ValueError('Có quá nhiều mục trong ổ C của HTKK.')
        try:
            found[path.name] = export_info(source, path)
        except (ValueError, OSError, RuntimeError):
            continue
    return found


def read_export(source, name, identity):
    """Read one chosen file under lock. Keep the exact bytes confirmed, never parse with a browser."""
    from xml.parsers import expat
    path = source / 'drive_c' / name
    changed = 'XML đã thay đổi. Chọn lại tệp đã kết xuất.'
    if export_info(source, path) != identity:
        raise ValueError(changed)
    flags = getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    with open(path, 'rb', opener=lambda n, f: os.open(n, f | flags)) as fp:
        st = os.fstat(fp.fileno())
        if office.file_identity(st) != identity or st.st_nlink != 1:
            raise ValueError(changed)
        data = fp.read(identity[2] + 1)
        if office.file_identity(os.fstat(fp.fileno())) != identity:
            raise ValueError(changed)
    if len(data) != identity[2] or export_info(source, path) != identity:
        raise ValueError(changed)

    # Small UTF-8 HTKK trial exports only. Reject DTDs, stylesheets and foreign markup.
    ns = 'http://kekhaithue.gdt.gov.vn/TKhaiThue|'
    depth = 0

    def reject(*_):
        raise ValueError('Chỉ hỗ trợ XML HTKK thử nghiệm UTF-8, không có DTD hay lệnh xử lý.')

    def start(tag, attrs):
        nonlocal depth
        if (not tag.startswith(ns) or (not depth and tag != ns + 'HSoThueDTu')
                or depth >= 64 or len(attrs) > 32):
            reject()
        depth += 1

    def end(tag):
        nonlocal depth
        depth -= 1

    parser = expat.ParserCreate('UTF-8', '|')
    parser.StartDoctypeDeclHandler = parser.ProcessingInstructionHandler = reject
    parser.ExternalEntityRefHandler = parser.EntityDeclHandler = reject
    parser.StartElementHandler, parser.EndElementHandler = start, end
    parser.XmlDeclHandler = lambda version, enc, standalone: reject() if enc and enc.lower() != 'utf-8' else None
    try:
        if b'\0' in data:
            reject()
        parser.Parse(data, True)
    except expat.ExpatError:
        raise ValueError('XML không đọc được. Hãy kết xuất lại trong HTKK.') from None
    return data


def attach_export(prefix, args, folder, data):
    """One 0400 snapshot on tmpfs. Never expose the source drive or an existing document."""
    guest = '/home/user/prefix/drive_c/NVXML'
    drive = prefix / 'drive_c'
    bridge_policy.guard_offline(args)
    if (prefix.name != office.ITAX.sha256 or drive.resolve(strict=True) != drive
            or args.count('--bind') != 1 or args[args.index('--bind')+1:args.index('--bind')+3]
            != [str(prefix), '/home/user/prefix'] or guest in args
            or args[-3:] != ['-Dorg.eclipse.swt.browser.IEVersion=11001', '-jar', 'itaxviewer.jar']
            or args.count('/usr/bin/python3') != 1 or folder.resolve(strict=True) != folder
            or any(folder.iterdir()) or not 1 <= len(data) <= 1024**2
            or (os.name == 'posix' and (folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o077))):
        raise ValueError('Sai môi trường chuyển XML.')
    for item in drive.iterdir():
        if item.name.rstrip(' .').casefold() == 'nvxml':
            if (item.name != 'NVXML' or item.resolve(strict=True) != item or not item.is_dir()
                    or any(item.iterdir())):
                raise ValueError('Ổ C đã có dữ liệu tại NVXML. Chưa chia sẻ tệp.')
    with open(folder / 'mau.xml', 'xb', opener=lambda n, f: os.open(n, f, 0o400)) as out:
        out.write(data)
    i = args.index('/usr/bin/python3')
    return bridge_policy.guard_offline(args[:i] + ['--ro-bind', str(folder), guest] + args[i:])
