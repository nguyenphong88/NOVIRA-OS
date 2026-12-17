#!/usr/bin/python3 -I
"""NOVIRA launcher for the distribution's installed MintReport diagnostics."""
from inspect import signature
import json
import os
from pathlib import Path
import platform
import sys


def install_presentation(app, brand):
    """Keep upstream reports, translation keys, command line and application ID."""
    product = brand['product_name'] + ' ' + brand['display_version']
    bits = '64-bit' if platform.machine() in ('x86_64', 'aarch64') else '32-bit'
    gtk = app.Gtk

    class SystemWindow(app.MintReportWindow):
        def create_info_row(self, key, value):
            if key == app._('Operating System'):
                value = f'{product} - Cinnamon {bits}'
            elif key == app._('Desktop Environment') and value == 'Cinnamon None':
                value = 'Cinnamon'
            return super().create_info_row(key, value)

        def __init__(self, application):
            super().__init__(application)
            if not hasattr(self, 'builder') or not hasattr(self.builder, 'get_objects'):
                return
            self.window.set_icon_name('novira-system')
            # GtkBuilder does not assign an ID to the header image. Limit the
            # change to the logo box, leaving icons in diagnostics untouched.
            for widget in self.builder.get_objects():
                if not isinstance(widget, gtk.Box):
                    continue
                context = widget.get_style_context()
                if not context.has_class('logo-box'):
                    continue
                css = gtk.CssProvider()
                css.load_from_data(b'.logo-box { background-color: shade(@theme_bg_color, 0.96); }')
                context.add_provider(css, gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
                for image in widget.get_children():
                    if isinstance(image, gtk.Image):
                        image.set_from_icon_name('novira-system', gtk.IconSize.DIALOG)

    app.MintReportWindow = SystemWindow


def supports_presentation(app):
    """Reject changed APIs before taking ownership of the GApplication ID."""
    try:
        signature(app.MintReportWindow.__init__).bind(None, None)
        signature(app.MintReportWindow.create_info_row).bind(None, 'key', 'value')
        signature(app.MyApplication.__init__).bind(None, 'com.linuxmint.reports',
                                                   app.Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        return callable(app._) and app.Gtk.get_major_version() == 3
    except (AttributeError, TypeError, ValueError):
        return False


def main():
    # Resolve only the installed system modules, never a file from the CWD.
    sys.path.insert(0, '/usr/lib/linuxmint/mintreport')
    try:
        import app
        from gi.repository import GLib
        brand = json.loads(Path('/usr/share/customos/branding/brand.json').read_bytes())
        if not supports_presentation(app):
            raise AttributeError('Unsupported MintReport presentation')
        install_presentation(app, brand)
        GLib.set_prgname('mintreport')
        application = app.MyApplication('com.linuxmint.reports', app.Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    except (ImportError, AttributeError, OSError, ValueError, KeyError, TypeError):
        # If Mint changes the API or the NOVIRA package is removed, keep the
        # distribution's own launcher available without restarting a running UI.
        original = '/usr/bin/mintreport'
        os.execv(original, [original, *sys.argv[1:]])
    return application.run(sys.argv)


if __name__ == '__main__':
    sys.exit(main())
