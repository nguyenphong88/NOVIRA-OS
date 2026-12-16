// SPDX-License-Identifier: GPL-3.0-or-later
// node tools/customos/test_panel.js
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const js = fs.readFileSync('custom/desktop/data/notification-center@novira/extension.js', 'utf8');
let data = '{"lunar":true,"search":"icon"}';
const GLib = {
    get_language_names: () => ['vi_VN'], get_user_config_dir: () => '/temp',
    build_filenamev: parts => parts.join('/'), FileTest: {}, file_test: () => true,
    file_get_contents: () => [true,data], file_set_contents: (_, text) => { data = text; },
};
const context = {imports: {ui:{main:{}},gi:{GLib},byteArray:{toString:x=>x}}};
vm.createContext(context);
vm.runInContext(js, context);
const {monthDays, groupByApp, compact, adjustDuration, loadPrefs, savePrefs} = context;
const feb = monthDays(2024,1,true);
assert.equal(feb.length,42);
assert.equal(feb[0].getDay(),1);
assert.equal(feb.filter(d => d.getMonth() === 1).length,29);
assert.equal(monthDays(2027,0,false)[0].getFullYear(),2026);
const a = {source:{title:'Nemo'}}, b = {...a};
const groups = groupByApp([a, {}, b, {_destroyed:true}]);
assert.equal(groups.get('Nemo')[0],b);
assert.equal(groups.get('Nemo')[1],a);
assert.equal(groups.get('Hệ thống').length,1);
assert.equal(compact('  1\n  2'), '1 2');
assert.equal(adjustDuration(5,-5),5);
assert.equal(adjustDuration(120,5),120);
for (const search of ['box','hide','icon']) {
    data = JSON.stringify({lunar:true,search,body:'must not persist'});
    loadPrefs();
    savePrefs();
    assert.deepEqual(JSON.parse(data), {lunar:true,search});
}
data = '{"lunar":"true","search":"bad"}';
loadPrefs();
savePrefs();
assert.deepEqual(JSON.parse(data), {lunar:false,search:'icon'});
console.log('Calendar grid, grouping, focus bounds and preference round-trip OK');
