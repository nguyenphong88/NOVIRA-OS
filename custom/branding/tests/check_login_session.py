#!/usr/bin/python3
"""Run inside the installed Linux guest. Read the session list Slick Greeter uses."""
import ctypes as c
import json
import shutil
import sys


def sessions():
    library = c.CDLL('liblightdm-gobject-1.so.0')
    glib = c.CDLL('libglib-2.0.so.0')
    library.lightdm_get_sessions.argtypes = []
    library.lightdm_get_sessions.restype = c.c_void_p
    glib.g_list_length.argtypes = [c.c_void_p]
    glib.g_list_length.restype = c.c_uint
    glib.g_list_nth_data.argtypes = [c.c_void_p, c.c_uint]
    glib.g_list_nth_data.restype = c.c_void_p
    fields = (library.lightdm_session_get_key, library.lightdm_session_get_session_type)
    for fn in fields:
        fn.argtypes = [c.c_void_p]
        fn.restype = c.c_char_p
    # LightDM owns the GList and strings.
    head = library.lightdm_get_sessions()
    return [tuple(fn(glib.g_list_nth_data(head, index)).decode() for fn in fields)
            for index in range(glib.g_list_length(head))]


if __name__ == '__main__':
    visible = sessions()
    report = shutil.which('mintreport')
    print(json.dumps(dict(sessions=visible, mintreport=report)))
    sys.exit(0 if visible == [('cinnamon', 'x')] and report == '/usr/local/bin/mintreport' else 1)
