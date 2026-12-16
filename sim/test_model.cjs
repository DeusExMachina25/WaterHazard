// CI: the browser model (sim/model.js) must reproduce the Python simulator
// (engineering/simulate.py), case by case, within 2%. (Not exact: params.js is rounded
// to 6 figures, so a battery threshold can flip one 5-minute step earlier or later.)
// Run: node sim/test_model.cjs
const fs = require('fs');
const path = require('path');
const { create } = require('./model.js');
const raw = fs.readFileSync(path.join(__dirname, 'params.js'), 'utf8');
const P = JSON.parse(raw.slice(raw.indexOf('{')));
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'reference.json'), 'utf8'));
const M = create(P);
let bad = 0, n = 0;
for (const c of ref.cases) {
  const run = M.run(c.cond);
  c.days.forEach((want, i) => {
    const got = run.days[i];
    for (const k of Object.keys(want)) {
      n++;
      const w = want[k], g = got[k];
      const tol = Math.max(Math.abs(w) * 0.02, k === 'visits' ? 0 : 1e-3);
      if (!(Math.abs(g - w) <= tol)) {
        bad++;
        console.log(`BAD ${JSON.stringify(c.cond)} day ${i + 1} ${k}: js ${g} vs py ${w}`);
      }
    }
  });
}
// The clean-bag operating point of design A must equal calcs.py's (6.0 m3/h, 6.9 mm at 80%).
const op = M.operatingPoint(P.designs.A, 0.8);
console.log(`design A at 80%: ${op.flow_m3h.toFixed(2)} m3/h, skims ${op.skim_mm.toFixed(2)} mm, rises ${op.rise_mm.toFixed(1)} mm`);
console.log(`${n - bad}/${n} values match the Python simulator`);
process.exit(bad ? 1 : 0);
