// node custom/desktop/tests/test_search.js
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const context = vm.createContext({}, {codeGeneration: {strings: false, wasm: false}});
vm.runInContext(fs.readFileSync(path.join(__dirname, '../search_helpers.js'), 'utf8'), context);
const calc = context.noviraCalculate;
for (const query of ['7-zip', '7-Zip File Manager', 'Zalo', 'MISA 2026', 'iTaxViewer',
    'C++', 'Báo cáo 12/2026', 'report.pdf', 'http://example.org', '1 / 0', '0/0',
    'sqrt(-1)', '5', '5.', '1+', 'max(', '0b100', '1;2', '1+1=2', '1+unknown',
    'Math.PI', '1+2'.repeat(100), '1,2', '1 2']) {
    assert.equal(calc(query), null, query);
}
for (const [expr, result] of Object.entries({
    '2+3*4':14, '(3+1) / 5':0.8, '2**3**2':512, '2^3':8, '1e2+2':102,
    '123%10':3, '1-1':0, 'sqrt(64)':8, 'max(2, pow(3,2))':9,
    'cos(PI)':-1, '-2 * 4':-8, '1 / .5':2, '2 + 3':5
})) assert.equal(calc(expr), result, expr);
function shortcut(key, id) {
    return {id:'novira-win-'+id.repeat(64)+'.desktop', name:'7-Zip File Manager (Novira-windows-bridge)',
        get_app_info: () => ({get_name: () => '7-Zip File Manager',
            get_string: () => '/usr/bin/novira-windows-bridge --installed '+key.repeat(64)+' abc def'})};
}
const first = shortcut('a', '3'), second = shortcut('b', '2'), native = {id:'native.desktop', name:'Native'};
const entries = [second, native, first];
context.noviraNameCopies(entries);
assert.deepEqual(entries.map(a=>a.name), ['7-Zip File Manager · 2','Native','7-Zip File Manager · 1']);
context.noviraNameCopies(entries.reverse());
assert.equal(second.name,'7-Zip File Manager · 2');
context.noviraNameCopies([first]);
assert.equal(first.name,'7-Zip File Manager');
console.log('Start search and duplicate names OK');
