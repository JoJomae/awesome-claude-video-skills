// prints shot boundaries (node shotlist.js <buildDir>) by loading the scene scripts in a sandbox
const fs = require('fs'), vm = require('vm'), path = require('path');
const B = process.argv[2] || '/tmp/winter-gate-vellum/build';
const ctx = { console, Math, module: undefined }; vm.createContext(ctx);
for (const f of ['lib.js', 'timing.js', 'cues.js', 'assets.js', 'wesley.js', 'sets.js', 'shots.js']) vm.runInContext(fs.readFileSync(path.join(B, f), 'utf8'), ctx, { filename: f });
const out = vm.runInContext('JSON.stringify({shots: SHOTS.map(s => [s.a, s.b]), cues: CUES})', ctx);
console.log(out);
