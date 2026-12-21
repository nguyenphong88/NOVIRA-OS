"""P0 decisions, outside Wine's writable tree. No network or updater transport here."""
from dataclasses import dataclass
import hashlib
import ipaddress
import os
from pathlib import Path
import re
import sqlite3
import stat
import uuid


OFFLINE = 'Ngoại tuyến cho cả tiến trình con. Không cấp Internet hoặc tự cập nhật.'
PURPOSES = ('internet', 'update')


def key(value):
    if not isinstance(value, str) or not re.fullmatch('[a-f0-9]{64}', value):
        raise ValueError('Invalid digest or application ID')
    return value


def private_store(folder):
    """Only open an app-owned registry in an existing trusted parent, never in a prefix."""
    folder = Path(folder)
    folder.mkdir(mode=0o700, exist_ok=True)
    if folder.resolve(strict=True) != folder or not folder.is_dir():
        raise ValueError('Invalid registry directory')
    path = folder / 'bridge.sqlite3'
    for item in (folder, path, *folder.glob('bridge.sqlite3-*')):
        if not item.exists() and not item.is_symlink():
            continue
        info = item.lstat()
        if ((item != folder and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1))
                or (os.name == 'posix' and (info.st_uid != os.getuid() or info.st_mode & 0o077))):
            raise ValueError('Unsafe registry path')
    if not path.exists():
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    db = sqlite3.connect(path, timeout=5, isolation_level='IMMEDIATE')
    db.execute('PRAGMA trusted_schema=OFF')
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA synchronous=FULL')
    return db


@dataclass(frozen=True)
class Target:
    """An exact HTTPS destination from a reviewed profile. No wildcard or caller URL."""
    host: str
    address: str
    port: int = 443

    def __post_init__(self):
        if (self.port != 443 or len(self.host) > 253 or '.' not in self.host
                or not re.search('[a-z]', self.host.split('.')[-1])
                or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', part)
                       for part in self.host.split('.'))
                or self.host.endswith(('.local', '.internal', '.localhost', '.home.arpa'))):
            raise ValueError('Invalid destination')
        ip = ipaddress.ip_address(self.address)
        # No IPv6 transition mechanisms, alternate encodings or automatic resolution.
        if (ip.version != 4 or str(ip) != self.address or not ip.is_global or ip.is_multicast
                or ip.is_reserved or ip.is_loopback or ip.is_link_local or ip.is_unspecified
                or self.address.startswith(('192.0.0.', '192.88.99.'))):
            raise ValueError('Destination outside policy')


@dataclass(frozen=True)
class Rule:
    app: str
    purpose: str
    target: Target
    release_sha: str

    def __post_init__(self):
        key(self.app)
        key(self.release_sha)
        if self.purpose not in PURPOSES or type(self.target) is not Target:
            raise ValueError('Invalid purpose or target')

    @property
    def fingerprint(self):
        fields = (self.app, self.purpose, self.target.host, self.target.address,
                  str(self.target.port), self.release_sha)
        return hashlib.sha256('\0'.join(fields).encode()).hexdigest()


@dataclass(frozen=True)
class Lease:
    rule: Rule
    generation: str
    session: str


class Policy:
    """Decisions for a local broker. One lease covers one launch and its descendants.

    The broker owns leases. They are never command-line credentials or Wine files.
    A broker must check before every request and close streams on revocation.
    The QR broker uses active() and its own exact, release-bound list of origins.
    """
    def __init__(self, db, rules=()):
        self.db = db
        self.rules = {}
        for rule in rules:
            name = (rule.app, rule.purpose)
            if name in self.rules:
                raise ValueError('Duplicate policy')
            self.rules[name] = rule
        self.live = {}
        db.execute('''CREATE TABLE IF NOT EXISTS permissions(
            app TEXT NOT NULL, purpose TEXT NOT NULL, generation TEXT NOT NULL,
            remembered TEXT, PRIMARY KEY(app,purpose))''')

    def _row(self, app, purpose):
        if purpose not in PURPOSES:
            raise ValueError('Unknown purpose')
        return self.db.execute('SELECT generation,remembered FROM permissions WHERE app=? AND purpose=?',
                               (key(app), purpose)).fetchone()

    def remembered(self, app, purpose):
        rule = self.rules.get((app, purpose))
        row = self._row(app, purpose)
        return bool(rule and row and row[1] == rule.fingerprint and self._current(rule))

    def _current(self, rule):
        # A broker may still be open during a version switch or a restore.
        if not self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='apps'").fetchone():
            return True
        return self.db.execute('SELECT current FROM apps WHERE id=?', (rule.app,)).fetchone() == (
            rule.release_sha,)

    def revoke(self, app, purpose):
        if purpose not in PURPOSES:
            raise ValueError('Unknown purpose')
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO permissions VALUES (?,?,?,NULL)',
                            (key(app), purpose, uuid.uuid4().hex))
        for token, lease in list(self.live.items()):
            if (lease.rule.app, lease.rule.purpose) == (app, purpose):
                self.live.pop(token)

    def request(self, app, purpose, ask):
        rule = self.rules.get((key(app), purpose))
        if not rule or not self._current(rule):
            return None
        old = self._row(app, purpose)
        if old and old[1] == rule.fingerprint:
            generation = old[0]
        else:
            choice = ask(rule)
            if choice not in ('once', 'remember'):
                self.revoke(app, purpose)
                return None
            generation = uuid.uuid4().hex
            with self.db:
                self.db.execute('BEGIN IMMEDIATE')
                if self._row(app, purpose) != old or not self._current(rule):
                    return None
                self.db.execute('INSERT OR REPLACE INTO permissions VALUES (?,?,?,?)',
                                (app, purpose, generation,
                                 rule.fingerprint if choice == 'remember' else None))
        lease = Lease(rule, generation, uuid.uuid4().hex)
        self.live[lease.session] = lease
        return lease

    def close(self, lease):
        self.live.pop(lease.session, None)

    def active(self, lease):
        if not lease or self.live.get(lease.session) != lease:
            return False
        app, purpose = lease.rule.app, lease.rule.purpose
        rule = self.rules.get((app, purpose))
        if not rule or rule != lease.rule:
            return False
        row = self._row(app, purpose)
        return bool(row and row[0] == lease.generation and self._current(rule))

    def allows(self, lease, app, purpose, target):
        return (self.active(lease) and type(lease.rule) is Rule
                and (app, purpose) == (lease.rule.app, lease.rule.purpose)
                and type(target) is Target and target == lease.rule.target)


def ask_permission(Gtk, label, rule):
    """Called only when a broker can enforce the displayed rule."""
    window = Gtk.MessageDialog(text='Quyền riêng cho ' + label)
    purpose = 'dùng Internet' if rule.purpose == 'internet' else 'tải bản cập nhật ứng dụng'
    window.format_secondary_text(
        f'Cho phép {purpose} qua {rule.target.host}:443 cho phiên bản này?\n'
        'Áp dụng cho cả tiến trình con. Không cấp quyền tệp hoặc tự cài bản cập nhật.')
    window.add_button('Từ chối', Gtk.ResponseType.CANCEL)
    window.add_button('Chỉ lần này', 1)
    window.add_button('Ghi nhớ', 2)
    window.set_default_response(Gtk.ResponseType.CANCEL)
    try:
        return {1: 'once', 2: 'remember'}.get(window.run(), 'deny')
    finally:
        window.destroy()


def guard_offline(args):
    """All launches, including the app-scoped broker, require a private network namespace."""
    if (args[:3] != ['/usr/bin/bwrap', '--unshare-all', '--die-with-parent']
            or '--clearenv' not in args or '--new-session' not in args
            or any(a in args for a in ('--share-net', '--args', '--bind-data', '--userns',
                                        '--userns2', '--pidns', '--preserve-fds'))):
        raise ValueError(OFFLINE)
    return args
