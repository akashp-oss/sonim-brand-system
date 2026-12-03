/* Second pass after pdf2html.py: makes every paragraph break its lines exactly where the approved file does.
   Usage: node whitepaper/scripts/fit_text.js whitepaper/src/<file>.html
   For each text block: 1) letter-spacing = Illustrator's tracking, measured from the final's line widths;
   2) text stays free-flowing (editable, rewraps) when it then wraps into the same lines; 3) otherwise the final's
   line breaks are kept as hard breaks. Prints the tracking found per text style (feeds the design rules). */
const fs = require('fs'), path = require('path'); const { chromium } = require('playwright');
(async () => {
  const file = path.resolve(process.argv[2]);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + file, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  const res = await p.evaluate(() => {
    const lines = el => { const r = document.createRange(); r.selectNodeContents(el); const rows = [];
      for (const q of r.getClientRects()) { if (q.width < .5) continue; const row = rows.find(x => Math.abs(x.top - q.top) < 3); if (row) { row.l = Math.min(row.l, q.left); row.r = Math.max(row.r, q.right); } else rows.push({ top: q.top, l: q.left, r: q.right }); }
      return rows.sort((a, c) => a.top - c.top); };
    const stats = {}, out = { free: 0, widened: 0, hard: 0 };
    for (const el of document.querySelectorAll('.tx[data-pw]')) {
      const pw = JSON.parse(el.dataset.pw), soft = el.innerHTML, hard = el.dataset.hard, n = +el.dataset.lines;
      // 1. tracking from the line widths (measured on the final's own lines)
      el.style.whiteSpace = 'nowrap'; el.innerHTML = hard; el.style.letterSpacing = '0px';
      const rows = lines(el), texts = hard.split('<br>').map(h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\s+$/, ''); });
      let num = 0, den = 0;
      rows.forEach((r, i) => { if (texts[i] && pw[i]) { num += pw[i] - (r.r - r.l); den += Math.max(1, texts[i].length - 1); } });
      const ls = den ? Math.round(num / den * 100) / 100 : 0;
      el.style.letterSpacing = ls ? ls + 'px' : '';
      const fsz = parseFloat(getComputedStyle(el).fontSize), key = `${getComputedStyle(el).fontWeight} ${fsz}px`;
      (stats[key] = stats[key] || []).push(ls / fsz);
      // 2. free text, same lines?
      el.style.whiteSpace = ''; el.innerHTML = soft;
      // same lines = same count and every line within 2% (or 4px) of the final's width
      const same = () => { const r = lines(el); return r.length === n && r.every((q, i) => Math.abs((q.r - q.l) - pw[i]) <= Math.max(4, pw[i] * .02)); };
      const w0 = parseFloat(el.style.width); let ok = same(), k = 0;
      for (const add of [2, 4, 7, 11]) { if (ok) break; el.style.width = (w0 + add) + 'px'; ok = same(); k = add; }
      if (ok) { k ? out.widened++ : out.free++; }
      else { el.style.width = w0 + 'px'; el.innerHTML = hard; el.style.whiteSpace = 'nowrap'; out.hard++; }
      delete el.dataset.pw; delete el.dataset.hard;
    }
    const tracking = Object.fromEntries(Object.entries(stats).map(([k, v]) => { v.sort((a, c) => a - c); return [k, Math.round(v[v.length >> 1] * 1000) / 1000 + 'em (median of ' + v.length + ')']; }));
    return { out, tracking, html: '<!doctype html>\n' + document.documentElement.outerHTML };
  });
  await b.close(); fs.writeFileSync(file, res.html);
  console.log(`${path.basename(file)}: ${res.out.free} paragraphs free-flowing, ${res.out.widened} after a few px more width, ${res.out.hard} with the final's line breaks`);
  console.log('tracking by style (letter-spacing / size):'); for (const [k, v] of Object.entries(res.tracking)) console.log('  ', k, v);
})();
