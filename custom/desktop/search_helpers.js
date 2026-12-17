// NOVIRA search helpers. Keep ordinary search text out of the calculator.
function noviraCalculate(raw) {
    const input = raw.trim();
    if (!input || input.length > 180 || !/[0-9]|PI|\bE\b/.test(input)) return null;
    const tokens = input.match(/(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?|[A-Za-z][A-Za-z_0-9]*|\*\*|\S/g);
    const constants = ['PI', 'E', 'LN2', 'LN10', 'LOG2E', 'LOG10E', 'SQRT1_2', 'SQRT2'];
    const functions = ['abs', 'acos', 'acosh', 'asin', 'asinh', 'atan', 'atanh', 'atan2',
        'cbrt', 'ceil', 'clz32', 'cos', 'cosh', 'exp', 'expm1', 'floor', 'fround',
        'hypot', 'imul', 'log', 'log10', 'log1p', 'log2', 'max', 'min', 'pow',
        'round', 'sign', 'sin', 'sinh', 'sqrt', 'tan', 'tanh', 'trunc'];
    let pos = 0;
    function take(token) {
        if (tokens[pos] !== token) return false;
        pos++;
        return true;
    }
    function atom() {
        if (take('(')) {
            const result = sum();
            if (!take(')')) throw new Error();
            return result;
        }
        const token = tokens[pos++];
        if (constants.includes(token)) return Math[token];
        if (functions.includes(token) && take('(')) {
            const args = [sum()];
            while (take(',')) args.push(sum());
            if (!take(')')) throw new Error();
            return Math[token](...args);
        }
        if (!/^[.\d]/.test(token)) throw new Error();
        return Number(token);
    }
    function power() {
        if (take('-')) return -power();
        if (take('+')) return power();
        const base = atom();
        return take('**') || take('^') ? base ** power() : base;
    }
    function product() {
        let value = power();
        while (pos < tokens.length) {
            if (take('*')) value *= power();
            else if (take('/')) value /= power();
            else if (take('%')) value %= power();
            else break;
        }
        return value;
    }
    function sum() {
        let value = product();
        while (pos < tokens.length) {
            if (take('+')) value += product();
            else if (take('-')) value -= product();
            else break;
        }
        return value;
    }
    try {
        const result = sum();
        return pos === tokens.length && Number.isFinite(result) && result !== Number(input) ? result : null;
    } catch (_) {
        return null;
    }
}

// Only adjust the in-memory Start labels of Bridge shortcuts. Never change Exec.
function noviraNameCopies(apps) {
    const groups = new Map();
    for (const app of apps) {
        if (!/^novira-win-[a-f0-9]{64}\.desktop$/.test(app.id)) continue;
        try {
            const info = app.get_app_info();
            const name = info.get_name();
            const key = /^\/usr\/bin\/novira-windows-bridge --installed ([a-f0-9]{64}) /.exec(info.get_string('Exec'));
            if (!key || !name) continue;
            if (!groups.has(name)) groups.set(name, []);
            groups.get(name).push({app, prefix: key[1]});
        } catch (_) { /* A removed or stale entry keeps its Cinnamon name. */ }
    }
    for (const [name, copies] of groups) {
        copies.sort((a, b) => a.prefix.localeCompare(b.prefix) || a.app.id.localeCompare(b.app.id));
        copies.forEach(({app}, i) => {
            app.name = copies.length === 1 ? name : name + ' · ' + (i + 1);
        });
    }
}
