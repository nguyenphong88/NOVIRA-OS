// SPDX-License-Identifier: GPL-3.0-or-later
const Main = imports.ui.main;
const PopupMenu = imports.ui.popupMenu;
const Util = imports.misc.util;
const GLib = imports.gi.GLib;
const items = new Map();
let changed = 0;
let pending = 0;

function init() {}

function refresh() {
    pending = 0;
    const vi = GLib.get_language_names()[0].startsWith('vi');
    for (const panel of Main.panelManager.getPanels()) {
        const menu = panel && panel._context_menu;
        if (!menu || items.has(menu) || typeof menu.addMenuItem !== 'function') continue;
        const manager = new PopupMenu.PopupMenuItem(vi ? 'Trình quản lý tác vụ' : 'Task Manager');
        const desktop = new PopupMenu.PopupMenuItem(vi ? 'Hiện màn hình nền' : 'Show desktop');
        manager.connect('activate', () => Util.spawnCommandLine('gnome-system-monitor'));
        desktop.connect('activate', () => global.workspace_manager.toggle_desktop(global.get_current_time()));
        menu.addMenuItem(manager, 0);
        menu.addMenuItem(desktop, 1);
        const destroy = menu.connect('destroy', () => items.delete(menu));
        items.set(menu, { manager, desktop, destroy });
    }
    return GLib.SOURCE_REMOVE;
}

function schedule() {
    if (!pending) pending = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, refresh);
}

function enable() {
    if (!changed) changed = global.settings.connect('changed::panels-enabled', schedule);
    schedule();
}

function disable() {
    if (changed) global.settings.disconnect(changed);
    if (pending) GLib.source_remove(pending);
    changed = pending = 0;
    for (const [menu, pair] of items) {
        menu.disconnect(pair.destroy);
        pair.manager.destroy();
        pair.desktop.destroy();
    }
    items.clear();
}
