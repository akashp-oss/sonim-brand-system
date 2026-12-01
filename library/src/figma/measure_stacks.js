/* Builds figma/stacks.json: which Figma text layers on each client poster sit together as an auto layout stack.
   Renders the library, measures every text layer (data-fid) and the Verizon logos, and groups
     - text under text: same left edge (2 px), same alignment, 0-60 px apart, equal gaps (2 px) -> column stack
     - "Now available at" + Verizon logo side by side -> row stack
   Usage: node library/src/figma/measure_stacks.js   (run once with stacks.json absent or empty, then rebuild). */
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2200, height: 2000 } });
  await p.goto('file://' + path.resolve(__dirname, '../../dist/Sonim_Brand_Template_Library.html') + '?figma'); await p.waitForTimeout(1500);
  const data = await p.evaluate(() => {
    const out = {};
    for (const ab of document.querySelectorAll('.frame .ab')) {
      const els = [...ab.querySelectorAll('[data-fid]')]; if (!els.length) continue;
      const A = ab.getBoundingClientRect();
      out[ab.closest('.frame').id] = els.map(e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
        return { id: e.dataset.fid, v: e.tagName.toLowerCase() === 'svg', l: r.left - A.left, t: r.top - A.top, r: r.right - A.left, b: r.bottom - A.top, al: cs.textAlign, name: e.dataset.name }; });
    }
    return out;
  });
  await b.close();
  const stacks = {};
  for (const [aid, els] of Object.entries(data)) {
    const groups = [], used = new Set();
    // rows: text + Verizon logo
    for (const v of els.filter(e => e.v)) {
      const t = els.find(e => !e.v && Math.abs(e.r - v.l) < 24 && Math.abs((e.t + e.b) / 2 - (v.t + v.b) / 2) < 18);
      if (t) { groups.push({ ids: [t.id, v.id], l: Math.round(t.l), t: Math.round(Math.min(t.t, v.t)), gap: Math.max(0, Math.round(v.l - t.r)), row: true, dy: [t.t, v.t].map(y => Math.round(y - Math.min(t.t, v.t))), name: 'Availability' }); used.add(t.id); used.add(v.id); }
    }
    // columns
    const tx = els.filter(e => !e.v && !used.has(e.id)).sort((a, c) => a.t - c.t);
    let cur = [];
    const flush = () => { if (cur.length > 1) { const gaps = cur.slice(1).map((e, i) => e.t - cur[i].b);
        groups.push({ ids: cur.map(e => e.id), l: Math.round(Math.min(...cur.map(e => e.l))), t: Math.round(cur[0].t), gap: Math.round(gaps.reduce((s, g) => s + g, 0) / gaps.length), name: 'Text stack' }); } cur = []; };
    for (const e of tx) {
      const last = cur[cur.length - 1];
      if (last) {
        const gap = e.t - last.b, prevGap = cur.length > 1 ? last.t - cur[cur.length - 2].b : null;
        const ok = Math.abs(e.l - last.l) <= 2 && e.al === last.al && gap >= -2 && gap <= 60 && (prevGap === null || Math.abs(gap - prevGap) <= 2);
        if (!ok) flush();
      }
      cur.push(e);
    }
    flush();
    if (groups.length) stacks[aid] = groups;
  }
  fs.writeFileSync(path.join(__dirname, 'stacks.json'), JSON.stringify(stacks, null, 1));
  console.log(Object.values(stacks).reduce((s, g) => s + g.length, 0), 'stacks in', Object.keys(stacks).length, 'posts');
})();
