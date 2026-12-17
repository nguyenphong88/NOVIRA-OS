// SPDX-License-Identifier: GPL-3.0-or-later
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname,
    '../data/notification-center@novira/extension.js'), 'utf8');
const context = {
    global: {stage: {set_key_focus(actor) { this.focus = actor; }}},
    St: {Align: {MIDDLE: 1}}, prefs: {search: 'box'}
};
const {TaskSearch, routeClock} = vm.runInNewContext(
    source.slice(source.indexOf('function routeClock'), source.indexOf('function monthDays')) +
    '\n({TaskSearch, routeClock})', context);

const center = {menu: {}, app: {actor: {}}, openCenter() { this.menu.isOpen = !this.menu.isOpen; }};
const clock = {actor: {}, menu: {toggle() {}}};
const original = clock.menu.toggle;
routeClock(center, clock);
routeClock(center, clock);
clock.menu.toggle();
assert.equal(center.menu.sourceActor, clock.actor);
clock.menu.toggle();
assert.equal(center.menu.sourceActor, center.app.actor);
routeClock(center, null);
assert.equal(clock.menu.toggle, original);
routeClock(center, clock);
const replacement = clock.menu.toggle = () => {};
routeClock(center, null);
assert.equal(clock.menu.toggle, replacement);

function box() {
    return {
        add(child) { assert.equal(child.parent, null); child.parent = this; },
        remove_child(child) { assert.equal(child.parent, this); child.parent = null; },
        show() { this.visible = true; }, hide() { this.visible = false; }
    };
}
const searchBox = box();
const entry = {
    parent: searchBox, clutter_text: {}, get_parent() { return this.parent; },
    add_style_class_name() {}, remove_style_class_name() {}, is_finalized() { return false; }
};
const search = Object.assign(Object.create(TaskSearch.prototype), {
    slot: box(), control: {...box(), width: 177}, text: {}, choices: [],
    start: {
        display: {searchView: {searchBox, searchEntry: entry}}, menu: {},
        on_applet_clicked() {
            // Removing a focused entry after opening would close the popup.
            assert.equal(entry.parent, context.prefs.search === 'box' ? search.slot : searchBox);
            entry.width = 5;
            this.menu.isOpen = !this.refuse;
        }
    }
});
for (const mode of ['box', 'icon', 'box']) {
    context.prefs.search = mode;
    search.render();
    search.openSearch();
    assert.equal(context.global.stage.focus, entry.clutter_text);
    if (mode === 'box') {
        assert.equal(search.slot.width, 177);
        assert.equal(entry.width, -1);
        assert.equal(searchBox.visible, false);
    }
    search.start.menu.isOpen = false;
    search.restoreEntry();
    assert.equal(entry.parent, searchBox);
    assert.equal(searchBox.visible, true);
}
search.start.refuse = true;
search.openSearch();
assert.equal(entry.parent, searchBox);
context.prefs.search = 'hide';
search.render();
assert.equal(search.slot.visible, false);
console.log('Clock routing, taskbar entry, icon mode, restore and hidden state OK');
