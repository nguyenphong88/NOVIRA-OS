"""Offline side-by-side update transactions. No downloaded commands, automatic updates or live data.

Callers supply locally reviewed builds and native verification/installation/health
adapters. No production signing or vendor updater adapter is registered.
"""
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tempfile
from urllib.parse import urlsplit
import uuid

from bridge_policy import key

# ACW-03, dev26. The signed 26.11.12 setup invokes the .11 uninstaller
# and offers to delete all data. Never treat this as an in-place update.
UNINSTALL_FIRST = frozenset({
    ('65ccc7667d2da32a8eaea8cb26b793573455bed9e61e893cf699a52236831c9f',
     'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'),
})


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stable_id(legacy_key):
    return digest(('novira:windows-bridge:app:1:' + key(legacy_key)).encode())


def fresh_slot():
    return digest(uuid.uuid4().bytes)


def regular(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or path.resolve(strict=True) != path:
        raise ValueError('Refuse indirect file')
    with path.open('rb') as src:
        if not os.path.samestat(info, os.fstat(src.fileno())):
            raise ValueError('Changed file')
        return hashlib.file_digest(src, 'sha256').hexdigest()


def manifest(root):
    """Fail closed for linked, special or shared files. No claim of database consistency."""
    if not root.is_dir() or root.resolve(strict=True) != root:
        raise ValueError('Invalid prefix')
    files = {}
    total = 0
    pending = [root]
    while pending:
        folder = pending.pop()
        for path in folder.iterdir():
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode) and path.resolve(strict=True) == path:
                pending.append(path)
                files[relative] = 'directory'
            else:
                files[relative] = regular(path)
                total += info.st_size
    return digest(json.dumps(files, sort_keys=True).encode()), total


def clone(root, target, expected):
    """Create only new, private directories. Never modify a previous generation."""
    if target.parent.resolve(strict=True) != target.parent:
        raise ValueError('Invalid snapshot parent')
    target.mkdir(mode=0o700)
    shutil.copytree(root, target, dirs_exist_ok=True, symlinks=True)
    target.chmod(0o700)
    if manifest(target) != expected or manifest(root) != expected:
        raise ValueError('Snapshot verification failed')


@dataclass(frozen=True)
class Build:
    family: str
    version: int
    kind: str
    source: str
    publisher: str
    installer: str
    main: str
    executable: str

    def __post_init__(self):
        key(self.installer)
        key(self.executable)
        key(self.publisher)
        path = PurePosixPath(self.main)
        url = urlsplit(self.source)
        if (self.family not in ('zalo', '7zip', 'htkk', 'itax', 'ultraviewer', 'misa')
                or type(self.version) is not int or self.version < 1
                or self.kind not in ('EXE', 'MSI') or not self.source.startswith('https://')
                or not url.hostname or url.hostname != url.netloc or url.query or url.fragment
                or not re.fullmatch(r'[a-z0-9.-]+\.[a-z]+', url.hostname)
                or not re.fullmatch(r'/[A-Za-z0-9._/-]+', url.path) or '..' in url.path.split('/')
                or not self.main.isprintable() or path.is_absolute() or '..' in path.parts
                or path.as_posix() != self.main or re.search(r'[:\\]', self.main)
                or path.suffix.lower() != '.exe'):
            raise ValueError('Unreviewed build type or path')

    def verify(self, prefix):
        if regular(prefix / 'drive_c' / self.main) != self.executable:
            raise ValueError('Executable changed. Manual review required')


class Releases:
    """Stable alias -> versioned directory. Caller owns the private SQLite store and lock."""
    def __init__(self, db, base, profiles, lock):
        self.db = db
        self.base = Path(base)
        if self.base.resolve(strict=True) != self.base or not self.base.is_dir():
            raise ValueError('Invalid prefix store')
        self.generations = self.base / '.generations'
        self.generations.mkdir(mode=0o700, exist_ok=True)
        if (self.generations.resolve(strict=True) != self.generations or not self.generations.is_dir()
                or (os.name == 'posix' and (self.generations.stat().st_uid != os.getuid()
                                            or self.generations.stat().st_mode & 0o077))):
            raise ValueError('Invalid generation directory')
        self.lock = lock
        self.profiles = {}
        for build in profiles:
            if build.installer in self.profiles:
                raise ValueError('Ambiguous release')
            self.profiles[build.installer] = build
        db.executescript('''
            CREATE TABLE IF NOT EXISTS apps (
                id TEXT PRIMARY KEY, legacy TEXT UNIQUE NOT NULL,
                current TEXT NOT NULL, slot TEXT UNIQUE NOT NULL, desktop TEXT UNIQUE NOT NULL);
            CREATE TABLE IF NOT EXISTS changes (
                token TEXT PRIMARY KEY, app TEXT NOT NULL REFERENCES apps(id),
                previous TEXT NOT NULL, previous_slot TEXT NOT NULL,
                backup TEXT NOT NULL, checksum TEXT NOT NULL, size INTEGER NOT NULL,
                candidate TEXT NOT NULL, next_slot TEXT NOT NULL, state TEXT NOT NULL);
        ''')

    def folder(self, slot):
        return (self.base if slot in self.profiles else self.generations) / key(slot)

    def lookup(self, installer):
        build = self.profiles.get(key(installer))
        if not build:
            raise ValueError('Unknown release. No publisher or source approval')
        return build

    def adopt(self, legacy, desktop, confirm):
        """Anchor the existing desktop file ID. Its name, icon and pinned copies never change."""
        build = self.lookup(legacy)
        command = (f'/usr/bin/novira-windows-bridge --installed {legacy} '
                   f'{build.main.encode().hex()} {build.executable}')
        if desktop != 'novira-win-' + digest(command.encode()) + '.desktop':
            raise ValueError('Unknown launcher')
        app = stable_id(legacy)
        prefix = self.folder(legacy)
        with self.lock(prefix):
            build.verify(prefix)
            if confirm(build) is not True:
                return None
            build.verify(prefix)
            with self.db:
                self.db.execute('INSERT INTO apps VALUES(?,?,?,?,?)', (app, legacy, legacy, legacy, desktop))
        return app

    def row(self, app):
        row = self.db.execute('SELECT legacy,current,slot,desktop FROM apps WHERE id=?',
                              (key(app),)).fetchone()
        if not row or stable_id(row[0]) != app:
            raise ValueError('Unknown application')
        return row

    def resolve(self, legacy, encoded, original):
        """For unchanged --installed entries, including copies pinned before migration."""
        initial = self.lookup(legacy)
        if (encoded, original) != (initial.main.encode().hex(), initial.executable):
            raise ValueError('Unknown original shortcut')
        _, current, slot, desktop = self.row(stable_id(legacy))
        selected = self.lookup(current)
        if (selected.family, selected.publisher) != (initial.family, initial.publisher):
            raise ValueError('Inconsistent application identity')
        selected.verify(self.folder(slot))
        return slot, selected.main.encode().hex(), selected.executable, desktop

    def detect(self, app, installer_sha, channel):
        """Return a candidate only. In-app changes are never accepted as proof of an update."""
        current = self.lookup(self.row(app)[1])
        candidate = self.lookup(installer_sha)
        if (current.installer, candidate.installer) in UNINSTALL_FIRST:
            raise ValueError('Unsupported upgrade: installer asks to remove application data')
        if (channel not in ('manual', 'in-app') or candidate.family != current.family
                or current.publisher != candidate.publisher or candidate.version <= current.version):
            raise ValueError('Not an application upgrade')
        if candidate.family == 'misa':
            raise ValueError('Require consistent SQL and application backup')
        return candidate

    def pending(self, app):
        """A crash before commit leaves the last selected generation untouched."""
        self.row(app)
        return [row[0] for row in self.db.execute(
            "SELECT token FROM changes WHERE app=? AND state='staging'", (app,))]

    def abandon(self, app, token, *, confirm, stopped):
        """Close an interrupted record after review. Never resume or remove any files."""
        old = self.row(app)
        if key(token) not in self.pending(app):
            raise ValueError('Unknown pending transaction')
        root = self.folder(old[2])
        with self.lock(root):
            if self.row(app) != old or stopped(root) is not True:
                raise ValueError('Application busy')
            self.lookup(old[1]).verify(root)
            if confirm(token) is not True:
                return False
            with self.db:
                if self.db.execute("""UPDATE changes SET state='abandoned'
                    WHERE app=? AND token=? AND state='staging' AND previous_slot=?""",
                                   (app, token, old[2])).rowcount != 1:
                    raise ValueError('Transaction changed')
            return True

    def _switch(self, app, old, slot, current, token, state, prior):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            if self.row(app) != old:
                raise ValueError('Application changed concurrently')
            if self.db.execute('UPDATE changes SET state=? WHERE token=? AND app=? AND state=?',
                               (state, token, app, prior)).rowcount != 1:
                raise ValueError('Transaction no longer pending')
            self.db.execute('UPDATE apps SET current=?,slot=? WHERE id=?', (current, slot, app))
            # No inherited grants, including after rollback.
            if self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='permissions'").fetchone():
                self.db.execute('DELETE FROM permissions WHERE app=?', (app,))

    def upgrade(self, app, artifact, source, channel, *, authenticate, confirm, stopped, apply, reopen,
                revalidate=None):
        """Run only an explicit approved, signed manual transaction in a fresh directory."""
        old = self.row(app)
        before = self.lookup(old[1])
        candidate = self.detect(app, regular(artifact), channel)
        if channel != 'manual':
            raise ValueError('In-app update requires a separate manual import')
        if source != candidate.source or artifact.suffix.lower() != '.' + candidate.kind.lower():
            raise ValueError('Mismatch in source or type')
        if authenticate(artifact, candidate) is not True:
            raise ValueError('Unverified publisher')
        if confirm(before, candidate) is not True:
            return None
        root = self.folder(old[2])
        with self.lock(root):
            if self.row(app) != old or self.pending(app) or stopped(root) is not True:
                raise ValueError('Require a stopped and consistent app')
            before.verify(root)
            if revalidate is not None and revalidate(app, before, candidate) is not True:
                raise ValueError('Update offer changed')
            stamp = manifest(root)
            if shutil.disk_usage(self.base).free < 2 * stamp[1] + artifact.stat().st_size:
                raise ValueError('Insufficient snapshot space')
            token, backup, slot = fresh_slot(), fresh_slot(), fresh_slot()
            with self.db:
                self.db.execute('INSERT INTO changes VALUES(?,?,?,?,?,?,?,?,?,?)',
                                (token, app, old[1], old[2], backup, *stamp, candidate.installer, slot, 'staging'))
            try:
                clone(root, self.folder(backup), stamp)
                dest = self.folder(slot)
                clone(self.folder(backup), dest, stamp)
                # Never hand the installer a writable original, a live prefix or backup.
                with tempfile.TemporaryDirectory(dir=self.generations) as tmp:
                    payload = Path(tmp) / ('payload.' + candidate.kind.lower())
                    if regular(artifact) != candidate.installer:
                        raise ValueError('Changed installer')
                    shutil.copyfile(artifact, payload)
                    if (regular(payload) != candidate.installer or authenticate(payload, candidate) is not True
                            or regular(payload) != candidate.installer):
                        raise ValueError('Changed installer')
                    if apply(dest, payload, candidate) is not True:
                        raise ValueError('Installation failed')
                candidate.verify(dest)
                if reopen(dest, candidate) is not True or stopped(dest) is not True:
                    raise ValueError('Reopen check failed')
                candidate.verify(dest)
                manifest(dest)
                if stopped(root) is not True or manifest(root) != stamp or manifest(self.folder(backup)) != stamp:
                    raise ValueError('Source or backup changed')
                if revalidate is not None and revalidate(app, before, candidate) is not True:
                    raise ValueError('Update offer changed')
                self._switch(app, old, slot, candidate.installer, token, 'active', 'staging')
            except Exception:
                with self.db:
                    self.db.execute("UPDATE changes SET state='failed' WHERE token=? AND state='staging'", (token,))
                raise
        return token

    def restore(self, app, token, *, confirm, stopped, reopen):
        old = self.row(app)
        saved = self.db.execute('''SELECT previous,backup,checksum,size FROM changes
            WHERE token=? AND app=? AND candidate=? AND next_slot=? AND state='active' ''',
                                (key(token), app, old[1], old[2])).fetchone()
        if not saved:
            raise ValueError('No matching active transaction')
        previous = self.lookup(saved[0])
        if confirm(self.lookup(old[1]), previous) is not True:
            return False
        root = self.folder(old[2])
        with self.lock(root):
            if stopped(root) is not True or self.row(app) != old or self.pending(app):
                raise ValueError('Application busy')
            backup = self.folder(saved[1])
            if manifest(backup) != saved[2:]:
                raise ValueError('Corrupt backup')
            slot = fresh_slot()
            restored = self.folder(slot)
            clone(backup, restored, saved[2:])
            previous.verify(restored)
            if reopen(restored, previous) is not True or stopped(restored) is not True:
                raise ValueError('Restored app failed to reopen')
            previous.verify(restored)
            manifest(restored)
            if stopped(root) is not True or manifest(backup) != saved[2:]:
                raise ValueError('Application busy or backup changed')
            self._switch(app, old, slot, previous.installer, token, 'restored', 'active')
        return True
