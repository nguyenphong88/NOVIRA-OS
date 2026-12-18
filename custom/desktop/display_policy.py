#!/usr/bin/python3 -I
"""Event-driven monitor and Lite preferences for NOVIRA Cinnamon."""
import json
import math

PREFS = 'org.novira.desktop'
INTERFACE = 'org.cinnamon.desktop.interface'
SHELL = 'org.cinnamon'
NEMO = 'org.nemo.preferences'
LITE = ((SHELL, 'desktop-effects', 'b', False),
        (INTERFACE, 'enable-animations', 'b', False),
        (NEMO, 'thumbnail-threads', 'i', 1),
        (NEMO, 'thumbnail-limit', 't', 32 * 1024 * 1024),
        (NEMO, 'show-image-thumbnails', 's', 'local-only'))


def recommended(width, height, mm_w, mm_h, scale):
    """Use logical DPI, not raw pixel count. Skip ambiguous EDID and rotated mismatches."""
    if min(width, height) < 720 or min(mm_w, mm_h) < 100 or scale != 1:
        return None
    x, y = width * 25.4 / mm_w, height * 25.4 / mm_h
    if not (60 <= x <= 360 and 0.90 <= x/y <= 1.10):
        return None
    dpi = (x + y) / 2
    factor = 1.50 if dpi >= 185 else 1.25 if dpi >= 135 else 1.10 if dpi >= 115 else 1.0
    # Leave enough logical space for Cinnamon Settings on small notebooks.
    return min(factor, 1.0 if height < 850 else 1.25 if height < 1150 else 1.5)


def monitor_factor():
    import gi
    gi.require_version('Gdk', '3.0')
    from gi.repository import Gdk
    screen = Gdk.Display.get_default()
    if not screen or screen.get_n_monitors() != 1:
        return None
    monitor = screen.get_monitor(0)
    geom = monitor.get_geometry()
    return recommended(geom.width, geom.height, monitor.get_width_mm(),
                       monitor.get_height_mm(), monitor.get_scale_factor())


def apply_values(entries):
    # Revert partial writes if a policy lock changes while applying.
    if any(not obj.is_writable(key) for obj, key, _ in entries):
        raise ValueError('locked')
    done = []
    try:
        for obj, key, value in entries:
            old = obj.get_user_value(key)
            if value is None:
                obj.reset(key)
            elif not obj.set_value(key, value):
                raise ValueError(key)
            done.append((obj, key, old))
    except Exception:
        for obj, key, old in reversed(done):
            if old is None:
                obj.reset(key)
            else:
                obj.set_value(key, old)
        raise


def scale_display(settings, variant, mode=None, detected=None):
    prefs, interface, shell = settings(PREFS), settings(INTERFACE), settings(SHELL)
    prior = prefs.get_double('last-scale')
    factor = interface.get_double('text-scaling-factor')
    heights = shell.get_strv('panels-height')
    choice = prefs.get_string('scale-mode') if mode is None else mode
    if choice not in ('auto', 'manual', '100', '110', '125', '150'):
        raise ValueError('unexpected scale')
    if mode is None:
        if choice != 'auto':
            return choice
        if ((prior <= 0 and (interface.get_user_value('text-scaling-factor') is not None or factor != 1))
                or (prior > 0 and not math.isclose(factor, prior, abs_tol=0.001))):
            choice = 'manual'
    entries = []
    if mode is not None or choice != prefs.get_string('scale-mode'):
        entries.append((prefs, 'scale-mode', variant('s', choice)))
    target = detected if choice == 'auto' else None if choice == 'manual' else int(choice) / 100
    if target is not None and choice == 'auto':
        flags = settings('org.cinnamon.muffin').get_strv('experimental-features')
        if ('x11-randr-fractional-scaling' in flags or
                interface.get_uint('scaling-factor') > 1):
            target = None
    if target is not None:
        if target not in (1.0, 1.1, 1.25, 1.5):
            raise ValueError('unsupported scale')
        if target != prior:
            entries.append((prefs, 'last-scale', variant('d', target)))
        if factor != target:
            entries.append((interface, 'text-scaling-factor', variant('d', target)))
        # Never replace custom-height or multi-panel setups.
        if (shell.get_strv('panels-enabled') == ['1:0:bottom']
                and heights == ['1:' + str(round(40 * (prior if prior > 0 else 1)))]
                and heights != ['1:' + str(round(40 * target))]):
            entries.append((shell, 'panels-height', variant('as', ['1:' + str(round(40 * target))])))
    apply_values(entries)
    return choice


def lite_mode(settings, variant, enabled):
    prefs = settings(PREFS)
    raw = prefs.get_string('lite-restore')
    if bool(raw) == enabled:
        return
    previous = {} if enabled else json.loads(raw)
    if not isinstance(previous, dict) or set(previous) - {opt[1] for opt in LITE}:
        raise ValueError('invalid Lite state')
    entries = []
    for schema, key, kind, value in LITE:
        obj = settings(schema)
        now = obj.get_value(key).unpack()
        if enabled:
            if ((key == 'show-image-thumbnails' and now != 'always') or
                    (key == 'thumbnail-limit' and now <= value) or now == value):
                continue
            previous[key] = now if obj.get_user_value(key) is not None else None
            entries.append((obj, key, variant(kind, value)))
        elif key in previous and now == value:
            old = previous[key]
            entries.append((obj, key, None if old is None else variant(kind, old)))
    entries.append((prefs, 'lite-restore', variant('s', json.dumps(previous) if enabled else '')))
    apply_values(entries)


if __name__ == '__main__':
    from gi.repository import Gio, GLib
    scale_display(Gio.Settings.new, GLib.Variant, detected=monitor_factor())
    Gio.Settings.sync()
