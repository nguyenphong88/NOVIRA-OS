"""Report the XIM styles offered to an X11 application in the QA session.

This does not create a window, send any keystrokes or change the input method.
Compare with the exact style requested by WordCraft 0.21.0's winit on X11.
"""
import ctypes as c
import json
import locale
import os


class Styles(c.Structure):
    _fields_ = [('count_styles', c.c_ushort), ('supported_styles', c.POINTER(c.c_ulong))]


def probe():
    if os.geteuid() == 0 or not os.environ.get('DISPLAY'):
        raise SystemExit('Run as the desktop user under X11')
    ctype = locale.setlocale(locale.LC_CTYPE, '')
    x = c.CDLL('libX11.so.6')
    ptr = c.c_void_p
    x.XSetLocaleModifiers.argtypes, x.XSetLocaleModifiers.restype = [c.c_char_p], c.c_char_p
    x.XOpenDisplay.argtypes, x.XOpenDisplay.restype = [c.c_char_p], ptr
    x.XOpenIM.argtypes, x.XOpenIM.restype = [ptr, ptr, c.c_char_p, c.c_char_p], ptr
    x.XGetIMValues.argtypes, x.XGetIMValues.restype = [ptr], c.c_char_p
    x.XFree.argtypes = x.XCloseIM.argtypes = x.XCloseDisplay.argtypes = [ptr]
    display = x.XOpenDisplay(None)
    if not display:
        raise SystemExit('Cannot open display')
    im = None
    styles = c.POINTER(Styles)()
    try:
        modifiers = x.XSetLocaleModifiers(b'')
        im = x.XOpenIM(display, None, None, None)
        if not im:
            raise SystemExit('XOpenIM failed')
        if x.XGetIMValues(im, c.c_char_p(b'queryInputStyle'), c.byref(styles), ptr()) or not styles:
            raise SystemExit('XIM did not return input styles')
        values = styles.contents.supported_styles[:styles.contents.count_styles]
        # X11/Xlib.h: XIMPreeditCallbacks | XIMStatusNothing
        return {'lc_ctype': ctype, 'charmap': locale.nl_langinfo(locale.CODESET),
                'modifiers': (modifiers or b'').decode(), 'styles': list(map(hex, values)),
                'wordcraft_inline_style': (0x002 | 0x400) in values}
    finally:
        if styles:
            x.XFree(styles)
        if im:
            x.XCloseIM(im)
        x.XCloseDisplay(display)


if __name__ == '__main__':
    print(json.dumps(probe()))
