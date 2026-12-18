"""Unprivileged UI policy: centralized branding and a packaged catalog provider.

No network requests, writable catalog trust, installation commands or privileged helper overrides.
"""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import json
from pathlib import Path

from .apps_api import ApiError, SearchPage, SiteApp, SiteAppDetail, SiteCategory, catalog_matches
from .catalog import CATALOG_FILE, CatalogError, localized, parse_catalog
from .i18n import prefers_vietnamese

BRAND_FILE = Path('/usr/share/customos/branding/brand.json')
LOGO_FILE = Path('/usr/share/customos/branding/logo.svg')
OWNER_HIDDEN = frozenset(('caramos-business', 'chitup-office', 'ky-so-da-nang', 'libreoffice', 'obsidian', 'onlyoffice', 'teams', 'wps-office', 'zalo-full'))
# P7 quarantine is separate from owner preferences. Keep installed apps manageable.
PENDING_INDEPENDENT_SOURCE = frozenset(('caramos-ky-so', 'vgca-xeonline', 'veyon-4-11', 'veyon-4-7'))
HIDDEN_BROWSE = OWNER_HIDDEN | PENDING_INDEPENDENT_SOURCE
# Reviewed bytes emitted by customos-app-catalog 0.1.4~dev1, including the final LF.
# Pin the actual helper path, never the UI's development data-dir override.
PACKAGED_SHA256 = '26bcb6f5d050ca4a690cbdc4f35c30b9cc3d8727513f1d890c0a843e192e1a43'
PACKAGED_SIZE = 95068


def load_packaged_catalog():
    """Verify and parse one bounded read of the offline development catalog."""
    error = ('Không xác minh được danh mục ứng dụng. Hãy kiểm tra gói customos-app-catalog.'
             if prefers_vietnamese() else
             'Cannot verify the application catalog. Check the customos-app-catalog package.')
    try:
        with CATALOG_FILE.open('rb') as stream:
            data = stream.read(PACKAGED_SIZE + 1)
    except OSError as exc:
        raise CatalogError(error) from exc
    if len(data) != PACKAGED_SIZE or hashlib.sha256(data).hexdigest() != PACKAGED_SHA256:
        raise CatalogError(error)
    # The inherited helper still performs independent recipe and protection checks.
    return parse_catalog(json.loads(data), recipe_dir=None)

def product_name():
    try:
        data = json.loads(BRAND_FILE.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            return 'NOVIRA'
        name = data.get('product_name')
        version = data.get('schema_version')
        # Both schemas carry the same plain-text product field. Do not coerce
        # booleans/floats into a schema version or feed controls to GTK labels.
        if (type(version) is int and version in (1, 2) and isinstance(name, str)
                and name.strip() and len(name) <= 80 and name.isprintable()):
            return name
    except (OSError, ValueError, TypeError):
        pass
    return 'NOVIRA'

def app_name():
    name = product_name()
    return f'Kho ứng dụng {name}' if prefers_vietnamese() else f'{name} App Center'

def developer_credit():
    return f'{product_name()} contributors; based on CaramOS by Vietnam Linux Family'

def live_session_notice():
    name = product_name()
    if prefers_vietnamese():
        return (f'Bạn đang dùng thử {name} từ USB: ứng dụng cài lúc này sẽ mất khi tắt máy. '
                f'Hãy cài {name} để giữ lại ứng dụng.')
    return (f'You are trying {name} from the USB: apps installed now are lost when the computer turns off. '
            f'Install {name} to keep them.')

def browse_catalog(catalog):
    """Filter browsing only; the window's inventory/helper retain original metadata."""
    apps = {key: app for key, app in catalog.apps.items() if key not in HIDDEN_BROWSE}
    steps = []
    for step in catalog.steps:
        ids = tuple(key for key in step.apps if key in apps)
        if ids:
            steps.append(replace(step, apps=ids, default=(), web_category='', link=None))
    return replace(catalog, apps=apps, steps=tuple(steps))

class LocalCatalog:
    """Actual SearchView API shape, backed solely by the already loaded packaged catalog."""
    def __init__(self, catalog):
        self.catalog = browse_catalog(catalog)
        self.pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix='customos-catalog')
        self._categories = {category.id: localized(category.title) for category in catalog.categories}

    def _site(self, app):
        return SiteApp(slug=app.id, name=app.name, short_desc=app.summary_text(), description=app.summary_text(),
                       icon_url='', flatpak_id=app.flatpak_id or app.flathub_alias, download_url='',
                       website_url=app.website, source_code_url='', license='', developer='', rating=None,
                       review_count=0, category_slug=app.category, category_name=self._categories.get(app.category, ''),
                       featured=False, verified=False)

    def categories(self, *, on_newer=None):
        return [SiteCategory(category.id, localized(category.title),
                             sum(app.category == category.id for app in self.catalog.apps.values()))
                for category in self.catalog.categories]

    def search(self, query, category='', page=1, *, on_newer=None):
        apps = catalog_matches(self.catalog, query) if query else list(self.catalog.apps.values())
        apps = [app for app in apps if not category or app.category == category]
        return SearchPage([self._site(app) for app in apps] if page == 1 else [], page, 1, len(apps))

    def featured_only(self, *, on_newer=None):
        return []  # The existing local picker offers the catalog; no remote promotions.

    def home_picks(self, *, on_newer=None):
        return []

    def detail(self, slug, *, on_newer=None):
        app = self.catalog.apps.get(slug)
        if app is None:
            raise ApiError('bad-answer', 'Application is outside the packaged CustomOS catalog')
        return SiteAppDetail(self._site(app), ())

    def icon_file(self, *_args, **_kwargs):
        return None  # Known catalog apps use their existing packaged/themed icons.

    def screenshot(self, *_args, **_kwargs):
        return None

    def prefetch(self):
        return None
