#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Extract pinned Slick Greeter sources and apply NOVIRA presentation changes."""
from pathlib import Path
import argparse
import hashlib
import tarfile

COMMIT = 'd1f81b4406d5a756d2274c3dbbbd39bd1bd0f6d4'
ARCHIVE = '2596948f068bfab4cf89033b514980326176b2c3e707858a5555a988fed78281'


def prepare(archive, target):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError('unexpected Slick Greeter archive')
    prefix = 'slick-greeter-' + COMMIT + '/src/'
    files = {}
    with tarfile.open(archive) as tar:
        for m in tar:
            if (m.isfile() and m.name.startswith(prefix) and m.name.endswith(('.vala', '.vapi'))
                    and m.name == prefix + Path(m.name).name):
                files[Path(m.name).name] = tar.extractfile(m).read().decode()
    def edit(file, old, new):
        name = file + '.vala'
        if files[name].count(old) != 1:
            raise ValueError('review ' + file + ' ' + old)
        files[name] = files[name].replace(old, new)

    def replace_block(file, start, end, new):
        source = files[file + '.vala']
        a = source.index(start)
        edit(file, source[a:source.index(end, a)], new)

    # Paint only behind the greeter. The desktop wallpaper and unlock dialog stay independent.
    edit('background', 'draw_full (c, flags);', '''draw_full (c, flags);
        c.save ();
        double w = get_allocated_width ();
        double h = get_allocated_height ();
        var blue = new Cairo.Pattern.linear (0, 0, w * 0.58, h);
        blue.add_color_stop_rgba (0, 0.015, 0.18, 0.45, 0.96);
        blue.add_color_stop_rgba (0.45, 0.01, 0.40, 0.84, 0.94);
        blue.add_color_stop_rgba (0.83, 0.02, 0.19, 0.47, 0.95);
        blue.add_color_stop_rgba (1, 0.01, 0.05, 0.16, 0.99);
        c.set_source (blue);
        c.paint ();
        c.restore ();''')
    # The focused user no longer has the frosted dark box around their name.
    edit('dash-box', 'var width = get_allocated_width ();\n        var height = get_allocated_height ();',
         '''if (get_parent () != null && get_parent ().get_parent () is UserList)
            return base.draw (c);
        var width = get_allocated_width ();
        var height = get_allocated_height ();''')
    edit('main-window', 'login_box.add (menubox);', 'login_box.pack_end (menubox, false, false, 0);')
    edit('main-window', 'var menualign = new Gtk.Alignment (0.0f, 0.0f, 1.0f, 0.0f);',
         '''var menualign = new Gtk.Alignment (1.0f, 0.5f, 0.0f, 0.0f);
        menualign.margin_right = 16;
        menualign.margin_bottom = 12;''')
    replace_block('main-window', 'var shadow_path = ', '        try',
                  'var shadow_style = "";\n')
    replace_block('menubar', '        var width = get_allocated_width ();',
                  '        foreach (var child in get_children ())', '')
    # Native account objects remain the only source of visible accounts.
    edit('main-window', 'private Gtk.Box login_box;', '''private Gtk.Box login_box;
    private Gtk.Overlay login_layer;
    private Gtk.ScrolledWindow account_view;
    private UserList users;

    private Gtk.Button account_row (PromptBox account)
    {
        var row = new Gtk.Button ();
        row.relief = Gtk.ReliefStyle.NONE;
        row.focus_on_click = false;
        var box = new Gtk.Box (Gtk.Orientation.HORIZONTAL, 8);
        var icon = new UserAvatar ();
        icon.is_small = true;
        var label = new Gtk.Label (account.label);
        label.ellipsize = Pango.EllipsizeMode.END;
        label.xalign = 0;
        label.override_color (Gtk.StateFlags.NORMAL, {1, 1, 1, 1});
        box.pack_start (icon, false, false, 0);
        box.pack_start (label, true, true, 0);
        row.add (box);
        row.get_accessible ().set_name (account.label);
        if (account == users.selected_entry)
            row.get_style_context ().add_class ("selected");
        var style = new Gtk.CssProvider ();
        try {
            style.load_from_data ("button {background: transparent; border: none; box-shadow: none; padding: 6px 12px; border-radius: 2px;} button.selected, button:hover, button:focus {background: rgba(135,206,255,0.28);}", -1);
            row.get_style_context ().add_provider (style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION);
        } catch (Error e) { warning ("Account style unavailable"); }
        row.clicked.connect (() => {
            if (users.sensitive && stack.top () == users && users.selected_entry != account)
                users.set_active_entry (account.id);
        });
        return row;
    }

    private uint refresh_id;
    private void update_accounts ()
    {
        if (refresh_id != 0) return;
        refresh_id = Idle.add (() => {
            refresh_id = 0;
            var box = new Gtk.Box (Gtk.Orientation.VERTICAL, 1);
            int count = 0;
            users.each_account ((account) => {
                box.pack_start (account_row (account), false, false, 0);
                count++;
            });
            if (account_view.get_child () != null)
                account_view.get_child ().destroy ();
            account_view.add (box);
            account_view.set_size_request (215, int.max (1, int.min (count, 3)) * 46);
            box.show_all ();
            account_view.get_child ().show ();
            account_view.visible = count > 1 && stack.top () == users;
            return false;
        });
    }''')
    edit('main-window', 'login_box.add (content_box);', '''login_layer = new Gtk.Overlay ();
        login_layer.add (content_box);
        login_layer.show ();
        login_box.pack_start (login_layer, true, true, 0);
        account_view = new Gtk.ScrolledWindow (null, null);
        account_view.set_policy (Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC);
        account_view.halign = Gtk.Align.START;
        account_view.valign = Gtk.Align.END;
        account_view.margin_left = 14;
        account_view.margin_bottom = 4;
        login_layer.add_overlay (account_view);''')
    edit('main-window', 'greeter_list = new UserList (background, menubar);',
         '''users = new UserList (background, menubar);
        greeter_list = users;
        users.accounts_changed.connect (update_accounts);
        users.entry_selected.connect (update_accounts);''')
    edit('main-window', 'stack.push (widget);', 'stack.push (widget);\n        update_accounts ();')
    edit('main-window', 'stack.pop ();', 'stack.pop ();\n        update_accounts ();')
    edit('greeter-list', 'protected List<PromptBox> entries = null;', '''protected List<PromptBox> entries = null;
    public signal void accounts_changed ();
    public delegate void VisitAccount (PromptBox account);
    public void each_account (VisitAccount visit)
    {
        foreach (var account in entries)
            visit (account);
    }''')
    edit('greeter-list', 'insert_entry (entry);', 'insert_entry (entry);\n        accounts_changed ();')
    edit('greeter-list', 'entries.remove (entry);', 'entries.remove (entry);\n        accounts_changed ();')
    edit('greeter-list', 'if (position > -1 * (int)(n_above + 1) && position < n_below + 1)',
         '''if ((this is UserList) ? Math.fabs (position) < 0.1 :
                (position > -1 * (int)(n_above + 1) && position < n_below + 1))''')
    edit('greeter-list', 'return row * grid_size - MainWindow.MENUBAR_HEIGHT;',
         '''if (this is UserList)
                return int.max (4, (get_allocated_height () - 256) / 2);
            return row * grid_size - MainWindow.MENUBAR_HEIGHT;''')
    edit('user-avatar', 'public const int AVATAR_SIZE = 32;', '''private int avatar_size {
        get { return is_small ? 32 : 148; }
    }''')
    edit('user-avatar', 'set_size_request(AVATAR_SIZE, AVATAR_SIZE);',
         'set_size_request(avatar_size, avatar_size);')
    edit('user-avatar', 'var pixel_size = AVATAR_SIZE *', 'var pixel_size = avatar_size *')
    edit('user-avatar', 'if (avatar_path != null)', '''set_size_request (avatar_size, avatar_size);
        if (avatar_path != null)''')
    edit('user-avatar', '''                hide();
            }
        }
        else
        {
            hide();
        }''', '''                fallback ();
            }
        }
        else
            fallback ();
    }

    private static Gdk.Pixbuf? compact;
    private static Gdk.Pixbuf? full;
    private void fallback ()
    {
        int size = avatar_size * get_scale_factor ();
        var cached = is_small ? compact : full;
        if (cached != null && cached.width == size) {
            set_pixbuf (cached);
            show ();
            return;
        }
        var icon = new Cairo.ImageSurface (Cairo.Format.ARGB32, size, size);
        var pen = new Cairo.Context (icon);
        pen.scale (size, size);
        pen.arc (0.5, 0.5, 0.495, 0, 2 * Math.PI);
        pen.set_source_rgba (0.96, 0.985, 1, 0.97);
        pen.fill ();
        pen.set_source_rgb (0.22, 0.35, 0.43);
        pen.set_line_width (0.034);
        pen.arc (0.5, 0.405, 0.14, 0, 2 * Math.PI);
        pen.stroke ();
        pen.arc (0.5, 0.745, 0.20, Math.PI, 2 * Math.PI);
        pen.stroke ();
        var pix = Gdk.pixbuf_get_from_surface (icon, 0, 0, size, size);
        if (is_small) compact = pix;
        else full = pix;
        set_pixbuf (pix);
        show ();''')
    edit('prompt-box', 'avatar_image.halign = Gtk.Align.START;',
         'avatar_image.halign = Gtk.Align.CENTER;\n        avatar_image.margin_right = 0;')
    edit('prompt-box', 'name_grid.attach (avatar_image, COL_AVATAR, ROW_NAME, 1, 1);',
         'name_grid.attach (avatar_image, 0, -1, 4, 1);')
    edit('prompt-box', ' name_label.halign = Gtk.Align.START;', ''' name_label.halign = Gtk.Align.FILL;
        name_label.hexpand = true;
        name_label.xalign = 0.5f;
        name_label.margin_bottom = 5;''')
    edit('prompt-box', 'name_grid.attach (align, COL_NAME_MESSAGE, ROW_NAME, 1, 1);',
         'name_grid.attach (align, COL_AVATAR, ROW_NAME, 1, 1);')
    edit('prompt-box', 'name_grid.attach (option_button, COL_NAME_OPTIONS, ROW_NAME, 1, 1);',
         '''var right = new Gtk.Box (Gtk.Orientation.HORIZONTAL, 0);
        right.add (option_button);
        right.show ();
        var balance = new Gtk.SizeGroup (Gtk.SizeGroupMode.HORIZONTAL);
        balance.add_widget (align);
        balance.add_widget (right);
        name_grid.attach (right, COL_NAME_OPTIONS, ROW_NAME, 1, 1);''')
    edit('prompt-box', ' name_label.override_font (Pango.FontDescription.from_string ("Ubuntu 13"));',
         ' name_label.override_font (Pango.FontDescription.from_string ("Be Vietnam Pro Medium 19"));')
    edit('prompt-box', 'option_button.hexpand = true;', 'option_button.hexpand = false;')
    edit('dash-entry', 'public static string font = "Ubuntu 14";',
         'public static string font = "Be Vietnam Pro 11";')
    edit('dash-entry', '* {padding-right: %dpx;}',
         '* {padding: 3px %dpx 3px 10px; min-height: 28px; border-radius: 2px;'
         ' border: 1px solid #acd9ff; background: rgba(3,24,58,0.83); color: white;'
         ' caret-color: white; box-shadow: none;} *:focus {border-bottom: 2px solid #51c9ff;}')
    edit('dash-entry', '''if (!gtk_style_context_lookup_color (context, "placeholder_text_color", out fg))
            fg.parse ("#888");''', 'fg.parse ("#e3f1ff");')
    target.mkdir(parents=True, exist_ok=False)
    for name, text in files.items():
        (target / name).write_text(text, encoding='utf8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.archive, args.output)
