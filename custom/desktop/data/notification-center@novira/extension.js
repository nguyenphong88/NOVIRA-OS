// SPDX-License-Identifier: GPL-3.0-or-later
// Notification contents live only in Cinnamon's own notification applet.
const Main = imports.ui.main;
const AppletManager = imports.ui.appletManager;
const { St, Clutter, Gio, GLib } = imports.gi;

const vi = GLib.get_language_names()[0].startsWith('vi');
const tr = (vn, en) => vi ? vn : en;
const NID = 'notifications@cinnamon.org';

const PopupMenu = imports.ui.popupMenu;
let lunar = null, search = null;
const settingsPath = GLib.build_filenamev([GLib.get_user_config_dir(), 'novira-panel.json']);
let prefs = { lunar: false, search: 'box' };

// Keep the stock clock, its format and timezone, but use the same flyout
// and lunar preference for clicks on the clock and the notification bell.
function routeClock(center, clock) {
    if (center.clockMenu === clock?.menu) return;
    if (center.clockMenu && center.clockMenu.toggle === center.openClock)
        center.clockMenu.toggle = center.clockToggle;
    center.clockMenu = clock?.menu;
    if (center.clockMenu) {
        center.clockToggle = center.clockMenu.toggle;
        center.openClock = (...args) => {
            // Cinnamon opens on press. The corresponding release must be
            // inside the current source actor or the popup closes immediately.
            if (!center.menu.isOpen) center.menu.sourceActor = clock.actor;
            try { center.openCenter(...args); }
            finally {
                if (!center.menu.isOpen) center.menu.sourceActor = center.app.actor;
            }
        };
        center.clockMenu.toggle = center.openClock;
    }
    else center.openClock = null;
}

function loadPrefs() {
    if (!GLib.file_test(settingsPath, GLib.FileTest.EXISTS)) return;
    try {
        const raw = GLib.file_get_contents(settingsPath)[1];
        const obj = JSON.parse(imports.byteArray.toString(raw));
        prefs.lunar = obj.lunar === true;
        if (['box','icon','hide'].includes(obj.search)) prefs.search = obj.search;
    } catch (e) { global.logError(e); }
}

function savePrefs() {
    try { GLib.file_set_contents(settingsPath, JSON.stringify(prefs)); }
    catch (e) { global.logError(e); }
}

class TaskSearch {
    constructor(start) {
        this.start = start;
        const panel = start.panel;
        const title = tr('Tìm kiếm','Search');
        this.control = new St.Button({can_focus:true, track_hover:true, accessible_name:title,
                                      style_class:'nv-search'});
        this.control.connect('clicked', () => this.openSearch());
        this.row = box(false, 'nv-search-row');
        this.row.add_actor(new St.Icon({icon_name:'edit-find-symbolic', icon_type:St.IconType.SYMBOLIC, icon_size:16}));
        this.text = label(title, 'nv-search-text');
        this.row.add_actor(this.text);
        this.control.set_child(this.row);
        // The popup manager keeps keyboard focus only in the menu and its
        // source actor. The real Cinnamenu input can move between the two.
        this.slot = box(false, 'nv-search-slot');
        this.slot.add_actor(this.control);
        start.actor.add_actor(this.slot);
        this.changed = start.menu.connect('open-state-changed', (_, open) => {
            if (open) this.layoutStart();
            else this.restoreEntry();
        });
        this.menu = new PopupMenu.PopupSubMenuMenuItem(title);
        this.choices = [];
        for (const [mode, name] of [['box',tr('Khung tìm kiếm','Search box')],
                                   ['icon',tr('Chỉ biểu tượng','Search icon only')],
                                   ['hide',tr('Ẩn','Hidden')]]) {
            const item = new PopupMenu.PopupMenuItem(name);
            item.connect('activate', () => {
                prefs.search = mode;
                savePrefs();
                this.render();
            });
            this.menu.menu.addMenuItem(item);
            this.choices.push({item, mode, name});
        }
        panel._context_menu.addMenuItem(this.menu, 0);
        this.destroyed = start.actor.connect('destroy', () => {
            this.destroyed = 0;
            this.dispose();
            schedule();
        });
        this.render();
    }

    layoutStart() {
        const d = this.start.display;
        if (!d?.mainBox || !d.bottomPane || !d.middlePane) return;
        d.mainBox.set_child_below_sibling(d.bottomPane, d.middlePane);
        const captions = {
            'system-lock-screen': tr('Khóa', 'Lock'),
            'system-log-out': tr('Đăng xuất', 'Sign out'),
            'system-shutdown': tr('Nguồn', 'Power')
        };
        for (const item of d.sidebar?.items || []) {
            const name = item.icon?.icon_name;
            if (item.app || !captions[name] || item.actor.has_style_class_name('nv-session')) continue;
            item.actor.add_style_class_name('nv-session');
            item.actor.accessible_name = captions[name];
            item.icon.icon_size = 18;
            item.icon.icon_type = St.IconType.SYMBOLIC;
            item.actor.add_actor(label(captions[name], 'nv-session-label'));
        }
    }

    openSearch() {
        const start = this.start;
        const d = start.display;
        const entry = d?.searchView?.searchEntry;
        // Move before opening. Removing an already focused entry closes
        // Cinnamon's popup synchronously and sends typing to the previous app.
        if (prefs.search === 'box' && !start.menu.isOpen && entry &&
            !this.moved && entry.get_parent() === d.searchView.searchBox) {
            this.moved = d;
            this.panelWidth = this.control.width;
            d.searchView.searchBox.remove_child(entry);
            d.searchView.searchBox.hide();
            this.control.hide();
            entry.add_style_class_name('nv-panel-entry');
            this.slot.width = this.panelWidth;
            this.slot.add(entry, {expand:true, y_fill:false, y_align:St.Align.MIDDLE});
        }
        if (!start.menu.isOpen) start.on_applet_clicked();
        if (!start.menu.isOpen || !entry) return this.restoreEntry();
        // Cinnamenu sets width to 5px during updateMenuSize().
        if (this.moved) entry.width = -1;
        global.stage.set_key_focus(entry.clutter_text);
    }

    restoreEntry() {
        const d = this.moved;
        if (!d) return;
        this.moved = null;
        this.slot.width = -1;
        const entry = d.searchView?.searchEntry;
        if (entry && !entry.is_finalized() && entry.get_parent() === this.slot) {
            this.slot.remove_child(entry);
            entry.remove_style_class_name('nv-panel-entry');
            entry.width = 5;
            d.searchView.searchBox.add(entry, {expand:true});
            d.searchView.searchBox.show();
        }
        this.render();
    }

    render() {
        this.slot.visible = prefs.search !== 'hide';
        this.control.visible = prefs.search !== 'hide';
        this.text.visible = prefs.search === 'box';
        for (const {item, mode, name} of this.choices)
            item.label.text = (prefs.search === mode ? '✓  ' : '    ') + name;
    }

    dispose() {
        if (this.changed) this.start.menu.disconnect(this.changed);
        this.changed = 0;
        this.restoreEntry();
        if (this.destroyed) this.start.actor.disconnect(this.destroyed);
        if (!this.slot.is_finalized()) this.slot.destroy();
        if (!this.menu.actor.is_finalized()) this.menu.destroy();
        search = null;
    }
}

function monthDays(year, month, monday) {
    const offset = (new Date(year, month, 1, 12).getDay() + (monday ? 6 : 0)) % 7;
    return Array.from({length: 42}, (_, i) => new Date(year, month, i + 1 - offset, 12));
}

function groupByApp(items) {
    const groups = new Map();
    for (let i = items.length - 1; i >= 0; i--) {
        const n = items[i];
        if (n._destroyed) continue;
        const name = n.source?.title || tr('Hệ thống', 'System');
        if (!groups.has(name)) groups.set(name, []);
        groups.get(name).push(n);
    }
    return groups;
}

function compact(text) {
    return String(text || '').replace(/\s+/g, ' ').trim();
}

function adjustDuration(current, delta) {
    return Math.max(5, Math.min(120, current + delta));
}

// Only postpone ordinary banners while focused. Never write a global DND
// setting. Cinnamon's own queue and urgent exceptions remain authoritative.
let duration = 30, until = 0, timer = 0, originalState = null;
let active = null, pending = 0, watch = 0, attempts = 0;
const tray = Main.messageTray;

function quietUpdate() {
    const busy = this._busy;
    this._busy = true;
    try { return originalState.call(this); }
    finally { this._busy = busy; }
}

function focus(minutes) {
    if (timer) GLib.source_remove(timer);
    timer = 0;
    until = 0;
    if (tray._updateState === quietUpdate) {
        tray._updateState = originalState;
        tray._updateState();
    }
    if (minutes) {
        originalState = tray._updateState;
        tray._updateState = quietUpdate;
        until = Date.now() + minutes * 60000;
        timer = GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, 5, () => {
            if (Date.now() >= until) {
                timer = 0;
                focus(0);
                if (active?.menu.isOpen) active.draw();
                return GLib.SOURCE_REMOVE;
            }
            if (active?.menu.isOpen) active.updateClock();
            return GLib.SOURCE_CONTINUE;
        });
    }
}

function box(vertical, css = '') {
    return new St.BoxLayout({vertical, style_class: css});
}
function label(text, css = '') {
    return new St.Label({text, style_class: css, y_align: Clutter.ActorAlign.CENTER});
}
function fill(parent, child) {
    parent.add(child, {expand: true, x_fill: true, y_fill: true});
}
function button(title, callback, css = 'nv-button', icon = '') {
    const b = new St.Button({style_class: css, can_focus: true, track_hover: true,
                             accessible_name: title});
    if (icon) b.set_child(new St.Icon({icon_name: icon, icon_type: St.IconType.SYMBOLIC, icon_size: 14}));
    else b.label = title;
    b.connect('clicked', callback);
    return b;
}
function icon(name, title, cb) {
    return button(title, cb, 'nv-icon', name + '-symbolic');
}

class Center {
    constructor(applet) {
        this.app = applet;
        this.source = applet.menu;
        this.nativeToggle = this.source.toggle;
        this.expanded = new Set();
        this.details = new Set();
        this.folded = false;
        this.theme = new Gio.Settings({schema_id: 'org.cinnamon.theme'});
        this.menu = new imports.ui.popupMenu.PopupMenu(applet.actor, St.Side.BOTTOM);
        const menu = this.menu;
        Main.uiGroup.add_actor(menu.actor);
        menu.actor.hide();
        menu.setCustomStyleClass('nv-center');
        applet.menuManager.addMenu(menu);
        menu.connect('open-state-changed', (_, open) => {
            if (!open) {
                menu.sourceActor = this.app.actor;
                this.expanded.clear();
                this.details.clear();
            }
        });
        this.openCenter = (...args) => {
            if (menu.isOpen) { menu.close(true); return; }
            if (this.source.isOpen) { this.source.close(true); return; }
            try {
                this.date = new Date();
                this.draw();
                menu.open(true);
            } catch (e) {
                global.logError(e);
                if (menu.isOpen) menu.close(false);
                this.nativeToggle.apply(this.source, args);
            }
        };
        this.source.toggle = this.openCenter;
        this.destroyed = this.source.connect('destroy', () => {
            this.destroyed = 0;
            this.dispose();
            schedule();
        });
        this.arrival = tray.connect('notify-applet-update', () => this.queueDraw());
    }

    queueDraw() {
        if (this.drawId || !this.menu.isOpen) return;
        this.drawId = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
            this.drawId = 0;
            if (this.menu.isOpen) this.draw();
            return GLib.SOURCE_REMOVE;
        });
    }

    dispose() {
        if (active === this) active = null;
        routeClock(this, null);
        if (this.source.toggle === this.openCenter) this.source.toggle = this.nativeToggle;
        if (this.destroyed) this.source.disconnect(this.destroyed);
        if (this.drawId) GLib.source_remove(this.drawId);
        tray.disconnect(this.arrival);
        this.menu.destroy();
    }

    draw() {
        const menu = this.menu;
        const mon = Main.layoutManager.findMonitorForActor(this.app.actor);
        const height = Math.floor(mon.height / global.ui_scale);
        const width = Math.min(344, Math.floor(mon.width / global.ui_scale) - 32);
        menu._slidePosition = mon.x + mon.width;
        const dark = /dark|black/i.test(this.theme.get_string('name'));
        menu.box.destroy_all_children();
        const root = box(true, dark ? 'nv-root nv-dark' : 'nv-root');
        root.set_style('width: ' + width + 'px;');
        menu.addActor(root);
        const top = box(true, 'nv-surface');
        const head = box(false, 'nv-head');
        fill(head, label(tr('Thông báo', 'Notifications'), 'nv-heading'));
        head.add_actor(icon(until ? 'notifications-disabled' : 'preferences-system',
            tr('Cài đặt thông báo', 'Notification settings'), () => {
                menu.close(false);
                this.app.on_btn_open_system_settings_clicked();
            }));
        const clear = button(tr('Xóa tất cả', 'Clear all'), () => {
            this.app._clear_all();
            this.queueDraw();
        });
        clear.reactive = this.app.notifications.length > 0;
        if (!clear.reactive) clear.opacity = 105;
        head.add_actor(clear);
        top.add_actor(head);
        const scroll = new St.ScrollView({x_fill:true, y_fill:true, y_align:St.Align.START});
        scroll.set_policy(St.PolicyType.NEVER, St.PolicyType.AUTOMATIC);
        const list = box(true, 'nv-list');
        scroll.add_actor(list);
        top.add_actor(scroll);
        root.add_actor(top);
        const groups = groupByApp(this.app.notifications);
        if (!groups.size) list.add_actor(label(tr('Không có thông báo', 'No notifications'), 'nv-empty'));
        for (const [name, entries] of groups) {
            const line = box(false, 'nv-app');
            const app = entries[0].source?.app;
            const image = app?.create_icon_texture?.(16 * global.ui_scale) ||
                new St.Icon({icon_name: 'dialog-information-symbolic', icon_size: 16});
            line.add_actor(image);
            fill(line, label(compact(name), 'nv-name'));
            list.add_actor(line);
            const more = this.expanded.has(name);
            for (const item of (more ? entries : entries.slice(0, 1))) list.add_actor(this.card(item));
            if (entries.length > 1) {
                const text = more ? tr('Thu gọn', 'Collapse') :
                    '+' + (entries.length - 1) + tr(' thông báo', ' more');
                const row = box(false, 'nv-more');
                row.add_actor(button(text, () => {
                    if (more) this.expanded.delete(name);
                    else this.expanded.add(name);
                    this.queueDraw();
                }));
                list.add_actor(row);
            }
        }
        const extra = box(false, 'nv-footer');
        fill(extra, box(false));
        extra.add_actor(button(tr('Xem đầy đủ', 'Full view'), () => {
            menu.close(false);
            this.nativeToggle.call(this.source, false);
        }, 'nv-link'));
        top.add_actor(extra);
        const small = height < 620;
        this.calendar(root, small);
        const cap = Math.min(880, height - 84);
        const calendarSpace = this.folded || small ? 89 : (prefs.lunar && lunar ? 432 : 346);
        scroll.set_style('height: ' + Math.max(82, cap - calendarSpace - 98) + 'px;');
    }

    card(n) {
        const card = box(true, 'nv-card');
        const bar = box(false, 'nv-timebar');
        const show = this.details.has(n);
        const date = n._timestamp;
        const clock = GLib.DateTime.new_from_unix_local(Math.floor(date.getTime() / 1000));
        const today = date.toDateString() === new Date().toDateString();
        bar.add_actor(label(clock.format(today ? '%H:%M' : '%d/%m  %H:%M'), 'nv-time'));
        bar.add_actor(icon(show ? 'pan-up' : 'pan-down', tr('Chi tiết', 'Details'), () => {
            if (show) this.details.delete(n);
            else this.details.add(n);
            this.queueDraw();
        }));
        fill(bar, box(false));
        bar.add_actor(icon('window-close', tr('Xóa thông báo', 'Dismiss notification'), () => {
            if (!n._destroyed) n.destroy();
            this.queueDraw();
        }));
        card.add_actor(bar);
        const title = n._titleLabel?.clutter_text?.text || '';
        const body = n._bodyUrlHighlighter?.actor?.clutter_text?.text || '';
        const open = new St.Button({can_focus: true, x_fill: true, style_class:'nv-open',
                                    accessible_name: compact(title || body)});
        const lines = box(true, 'nv-lines');
        for (const [value, style] of [[title, 'nv-title'], [body, 'nv-body']]) {
            if (!value) continue;
            const line = label(show ? value : compact(value), style);
            if (show) {
                line.clutter_text.line_wrap = true;
                line.clutter_text.line_wrap_mode = imports.gi.Pango.WrapMode.WORD_CHAR;
                line.clutter_text.ellipsize = imports.gi.Pango.EllipsizeMode.NONE;
            }
            lines.add_actor(line);
        }
        open.set_child(lines);
        open.connect('clicked', () => {
            this.menu.close(false);
            if (!n._destroyed) n._onClicked();
        });
        card.add_actor(open);
        return card;
    }

    calendar(root, small) {
        const cal = box(true, 'nv-surface nv-calendar');
        root.add_actor(cal);
        const today = new Date();
        const hdr = box(false, 'nv-datebar');
        const header = GLib.DateTime.new_now_local().format(vi ? '%A, %d/%m/%Y' : '%A, %B %e');
        fill(hdr, button(header, () => { this.date = new Date(); this.queueDraw(); }, 'nv-date'));
        if (lunar && !small) hdr.add_actor(button(tr('Âm lịch', 'Lunar'), () => {
            prefs.lunar = !prefs.lunar;
            savePrefs();
            this.queueDraw();
        }, prefs.lunar ? 'nv-stop' : 'nv-button'));
        if (!small) hdr.add_actor(icon(this.folded ? 'pan-up' : 'pan-down', tr('Lịch', 'Calendar'),
            () => { this.folded = !this.folded; this.queueDraw(); }));
        cal.add_actor(hdr);
        if (!small && !this.folded) {
            const grid = box(true, 'nv-grid');
            if (lunar && prefs.lunar)
                grid.add_actor(label(lunar.caramosLunarText(today, vi ? 'vi' : 'en'), 'nv-lunar-caption'));
            const row = box(false, 'nv-monthbar');
            const y = this.date.getFullYear(), m = this.date.getMonth();
            const month = GLib.DateTime.new_local(y, m+1, 1, 12, 0, 0).format('%B %Y');
            fill(row, label(vi ? 'Tháng ' + (m+1) + ', ' + y : month, 'nv-month'));
            for (const d of [-1, 1]) {
                row.add_actor(icon(d < 0 ? 'pan-up' : 'pan-down',
                    d < 0 ? tr('Tháng trước','Previous month') : tr('Tháng sau','Next month'),
                    () => { this.date = new Date(y, m+d, 1, 12); this.queueDraw(); }));
            }
            grid.add_actor(row);
            const week = box(false, 'nv-week');
            for (const day of (vi ? ['T2','T3','T4','T5','T6','T7','CN'] : ['Su','Mo','Tu','We','Th','Fr','Sa'])) {
                week.add_actor(label(day, 'nv-weekday'));
            }
            grid.add_actor(week);
            const days = monthDays(y,m,vi);
            for (let i=0; i<42; i+=7) {
                const week = box(false, 'nv-week');
                for (const day of days.slice(i, i+7)) {
                    const css = day.toDateString() === today.toDateString() ? ' nv-today' :
                        day.getMonth() !== m ? ' nv-muted' : '';
                    if (lunar && prefs.lunar) {
                        const data = lunar.caramosLunar(day.getDate(), day.getMonth()+1, day.getFullYear());
                        const cell = box(true, 'nv-dual' + css);
                        cell.add_actor(label(String(day.getDate()), 'nv-solar'));
                        cell.add_actor(label(data.day === 1 ? '1/' + data.month : String(data.day), 'nv-lunar'));
                        week.add_actor(cell);
                    } else week.add_actor(label(String(day.getDate()), 'nv-day' + css));
                }
                grid.add_actor(week);
            }
            cal.add_actor(grid);
        }
        const controls = box(false, 'nv-controls');
        const step = (value) => {
            duration = adjustDuration(duration, value);
            this.updateClock();
        };
        if (!until) controls.add_actor(icon('list-remove', tr('Giảm 5 phút','5 minutes less'), () => step(-5)));
        this.clock = label('', 'nv-minutes');
        this.updateClock();
        controls.add_actor(this.clock);
        if (!until) controls.add_actor(icon('list-add', tr('Thêm 5 phút','5 minutes more'), () => step(5)));
        fill(controls, box(false));
        controls.add_actor(button(until ? tr('Dừng','Stop') : tr('Tập trung','Focus'),
            () => { focus(until ? 0 : duration); this.queueDraw(); }, until ? 'nv-stop' : 'nv-button'));
        cal.add_actor(controls);
    }

    updateClock() {
        const remaining = until ? Math.max(1, Math.ceil((until-Date.now()) / 60000)) : duration;
        this.clock.text = remaining + tr(' phút', ' mins');
    }
}

function attach() {
    const app = AppletManager.filterDefinitionsByUUID(NID)[0]?.applet;
    if (active && (active.source !== app?.menu)) active.dispose();
    if (!active && app?.menu && app.menuManager && Array.isArray(app.notifications)
        && app._orientation === St.Side.BOTTOM) active = new Center(app);
    const clock = AppletManager.filterDefinitionsByUUID('calendar@cinnamon.org')[0]?.applet;
    if (active) routeClock(active, clock);
    const start = AppletManager.filterDefinitionsByUUID('Cinnamenu@json')[0]?.applet;
    if (search && search.start !== start) search.dispose();
    if (!search && start?.panel?._context_menu && start.actor.get_parent() &&
        start._orientation === St.Side.BOTTOM) search = new TaskSearch(start);
    return !!active && !!search && !!clock?.menu;
}

function schedule() {
    if (pending) return;
    attempts = 0;
    pending = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 750, () => {
        if (attach() || ++attempts >= 120) {
            pending = 0;
            return GLib.SOURCE_REMOVE;
        }
        return GLib.SOURCE_CONTINUE;
    });
}

function init() {}
function enable() {
    loadPrefs();
    Main.keybindingManager.addHotKey('novira-task-search', '<Super>s', () => {
        if (!search) attach();
        if (search) search.openSearch();
    });
    try {
        const lib = require('/usr/share/cinnamon/applets/calendar@cinnamon.org/calendar.js');
        if (typeof lib.caramosLunar === 'function' && typeof lib.caramosLunarText === 'function') lunar = lib;
    } catch (e) { global.logError(e); }
    if (!watch) watch = global.settings.connect('changed::enabled-applets', schedule);
    if (!attach()) schedule();
}
function disable() {
    Main.keybindingManager.removeHotKey('novira-task-search');
    if (watch) global.settings.disconnect(watch);
    if (pending) GLib.source_remove(pending);
    pending = watch = 0;
    if (active) active.dispose();
    if (search) search.dispose();
    if (timer) focus(0);
}
