// Offline contract test only. Cinnamon interaction requires a separate VM check.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const src = fs.readFileSync(path.join(__dirname, '../data/panel-menu/extension.js'), 'utf8');
for (const lang of ['vi_VN', 'en_US']) {
    let idle, changed, toggled = false, command;
    const contents = ['settings', 'applets'];
    class Item {
        constructor(label) { this.label = label; }
        connect(signal, cb) { assert.equal(signal, 'activate'); this.invoke = cb; }
        destroy() { contents.splice(contents.indexOf(this), 1); }
    }
    const menu = {
        addMenuItem(item, index) { contents.splice(index, 0, item); },
        connect(name, callback) { assert.equal(name, 'destroy'); this.callback = callback; return 12; },
        disconnect(id) { assert.equal(id, 12); }
    };
    const shell = vm.createContext({
        imports: {
            gi: {GLib: {get_language_names: () => [lang], idle_add(p, fn) { idle = fn; return 17; },
                       source_remove(id) {assert.equal(id, 17); idle = null;}}},
            misc: {util: {spawnCommandLine(cmd) { command = cmd; }}},
            ui: {main: {panelManager: {getPanels: () => [null, {_context_menu: menu}]}},
                 popupMenu: {PopupMenuItem: Item}}
        },
        global: {
            settings: {connect(name, cb) {changed = cb; return 11;}, disconnect(id) {assert.equal(id, 11);}},
            workspace_manager: {toggle_desktop(t) {assert.equal(t, 5); toggled = true;}},
            get_current_time: () => 5
        }
    });
    vm.runInContext(src, shell);
    shell.enable();
    idle();
    changed();
    idle();
    assert.equal(contents.length, 4);
    assert.equal(contents[0].label, lang === 'vi_VN' ? 'Trình quản lý tác vụ' : 'Task Manager');
    contents[0].invoke();
    contents[1].invoke();
    assert.equal(command, 'gnome-system-monitor');
    assert.ok(toggled);
    changed();
    shell.disable();
    assert.equal(idle, null);
    assert.deepEqual(contents, ['settings', 'applets']);
}
