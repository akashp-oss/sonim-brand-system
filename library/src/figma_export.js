/* "Copy for Figma" exporter (UI only, never part of an artboard).
   toFigma(ab) -> JSON layer tree that the Sonim Figma plugin (figma-plugin/) turns into native Figma layers:
     - one text layer per paragraph, wrapping at its real width, with bold / colour / size runs kept;
     - auto layout frames wherever the design stacks things (vertical stacks, rows, grids, two-column text);
     - photos as separate clipped image layers; icons, logo and notches as vectors.
   Figma's own SVG paste can't do any of this: it makes one text layer per line and drops mixed weights.
   Every coordinate is in artboard px, measured at 100% (the zoom transform is lifted while measuring). */
(function () {
  const R2 = v => Math.round(v * 100) / 100;
  const visible = el => { const cs = getComputedStyle(el); return cs.display !== 'none' && cs.visibility !== 'hidden' && +cs.opacity !== 0; };
  const skip = el => el.classList && (el.classList.contains('guide') || el.classList.contains('frame-tools'));
  function rgba(c) {
    const m = String(c).match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(parseFloat);
    const a = p.length > 3 ? p[3] : 1; if (a === 0) return null;
    return { r: R2(p[0] / 255 * 1000) / 1000, g: R2(p[1] / 255 * 1000) / 1000, b: R2(p[2] / 255 * 1000) / 1000, a };
  }
  const px = v => parseFloat(v) || 0;
  const fam = f => String(f).split(',')[0].trim().replace(/^["']|["']$/g, '');
  const pretty = s => s.replace(/[-_]+/g, ' ').replace(/^\w/, c => c.toUpperCase());
  function nameOf(el, fallback) {
    if (el.dataset && el.dataset.name) return el.dataset.name;
    const c = [...(el.classList || [])].find(c => !/^(tx|c\d+-\d+|abs|wpdoc|wp-.*)$/.test(c));
    return c ? pretty(c) : fallback || pretty(el.tagName.toLowerCase());
  }

  function measure(ab, fn) {
    const t = ab.style.transform; ab.style.transform = '';
    try { const R = ab.getBoundingClientRect(); return fn(b => ({ x: R2(b.left - R.left), y: R2(b.top - R.top), w: R2(b.width), h: R2(b.height) }), R); }
    finally { ab.style.transform = t; }
  }

  /* ---------- images: Figma takes PNG / JPEG / GIF, so everything else goes through a canvas ---------- */
  function imageData(img, shownW, shownH) {
    const src = img.currentSrc || img.src;
    const max = Math.max(1, Math.min(1, (2 * Math.max(shownW, shownH)) / Math.max(img.naturalWidth, img.naturalHeight)));
    if (/^data:image\/(png|jpe?g|gif);/.test(src) && max >= 1 && src.length < 6e6) return src;
    const k = Math.min(1, (2 * Math.max(shownW, shownH)) / Math.max(img.naturalWidth, img.naturalHeight));
    const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(img.naturalWidth * k)); c.height = Math.max(1, Math.round(img.naturalHeight * k));
    const g = c.getContext('2d'); g.drawImage(img, 0, 0, c.width, c.height);
    const alpha = /png|webp|svg|gif/i.test(src.slice(0, 40)) || /\.(png|webp|svg|gif)(\?|$)/i.test(src);
    try { return alpha ? c.toDataURL('image/png') : c.toDataURL('image/jpeg', 0.9); } catch (e) { return null; }
  }
  function imgBox(el, r) {
    const cs = getComputedStyle(el), nw = el.naturalWidth, nh = el.naturalHeight, fit = cs.objectFit;
    const k = fit === 'cover' ? Math.max(r.w / nw, r.h / nh) : fit === 'contain' ? Math.min(r.w / nw, r.h / nh) : fit === 'none' ? 1 : null;
    const dw = k === null ? r.w : nw * k, dh = k === null ? r.h : nh * k;
    const pos = cs.objectPosition.split(' ');
    const off = (v, free) => v.endsWith('%') ? free * parseFloat(v) / 100 : parseFloat(v) || 0;
    return { ix: R2(r.x + off(pos[0] || '50%', r.w - dw)), iy: R2(r.y + off(pos[1] || '50%', r.h - dh)), iw: R2(dw), ih: R2(dh) };
  }

  /* ---------- text ---------- */
  function runStyle(p) {
    const cs = getComputedStyle(p), size = px(cs.fontSize);
    return { family: fam(cs.fontFamily), weight: +cs.fontWeight || 400, italic: cs.fontStyle === 'italic', size: R2(size),
      lh: cs.lineHeight === 'normal' ? R2(size * 1.2) : R2(px(cs.lineHeight)), ls: cs.letterSpacing === 'normal' ? 0 : R2(px(cs.letterSpacing)),
      color: rgba(cs.color) || { r: 0, g: 0, b: 0, a: 1 }, underline: /underline/.test(cs.textDecorationLine), upper: cs.textTransform === 'uppercase' };
  }
  // collapse whitespace like the browser; returns [{text, style}] with <br> as "\n"
  function collect(root) {
    const out = []; let space = true;
    (function walk(n) {
      for (const c of n.childNodes) {
        if (c.nodeType === 3) {
          const st = runStyle(c.parentElement), pre = /pre/.test(getComputedStyle(c.parentElement).whiteSpace) && !/nowrap/.test(getComputedStyle(c.parentElement).whiteSpace);
          let t = pre ? c.data : c.data.replace(/\s+/g, ' ');
          if (space && !pre) t = t.replace(/^ /, '');
          if (!t) continue;
          if (st.upper) t = t.toUpperCase();
          out.push({ text: t, style: st, node: c }); space = / $/.test(t);
        } else if (c.nodeType === 1 && visible(c)) {
          if (c.tagName === 'BR') { out.push({ text: '\n', style: runStyle(c.parentElement) }); space = true; }
          else walk(c);
        }
      }
    })(root);
    while (out.length && /^\s*$/.test(out[out.length - 1].text)) out.pop();
    if (out.length) out[out.length - 1].text = out[out.length - 1].text.replace(/\s+$/, '');
    return out;
  }
  function textNode(parts, box, el, name) {
    let chars = '', runs = [];
    for (const p of parts) { const s = chars.length; chars += p.text; const last = runs[runs.length - 1];
      if (last && JSON.stringify(last.st) === JSON.stringify(p.style)) last.e = chars.length; else runs.push({ s, e: chars.length, st: p.style }); }
    if (!chars.trim()) return null;
    const cs = getComputedStyle(el);
    const align = { center: 'CENTER', right: 'RIGHT', end: 'RIGHT', justify: 'JUSTIFIED' }[cs.textAlign] || 'LEFT';
    const maxLh = Math.max(...runs.map(r => r.st.lh));
    return { t: 'text', name: name || chars.slice(0, 40), ...box, chars, runs: runs.map(r => ({ s: r.s, e: r.e, ...r.st })), align, single: !/\n/.test(chars) && box.h < maxLh * 1.5 };
  }
  const inlineOnly = el => [...el.querySelectorAll('*')].every(d => !visible(d) || (getComputedStyle(d).display === 'inline' && !/^(svg|img|IMG|SVG)$/.test(d.tagName) && !d.closest('svg')));
  const hasText = el => /\S/.test(el.textContent);

  /* ---------- build ---------- */
  function toFigma(ab) {
    return measure(ab, (rel) => {
      const rectOf = el => rel(el.getBoundingClientRect());
      function contentBox(el, r) {
        const cs = getComputedStyle(el);
        const l = px(cs.paddingLeft) + px(cs.borderLeftWidth), t = px(cs.paddingTop) + px(cs.borderTopWidth);
        return { x: R2(r.x + l), y: R2(r.y + t), w: R2(r.w - l - px(cs.paddingRight) - px(cs.borderRightWidth)), h: R2(r.h - t - px(cs.paddingBottom) - px(cs.borderBottomWidth)) };
      }
      // a paragraph broken across columns becomes one text layer per column
      function textBlocks(el, name) {
        const r = rectOf(el), cb = contentBox(el, r), parts = collect(el);
        const frags = [...el.getClientRects()].map(b => rel(b)).filter(b => b.w > 1 && b.h > 1);
        if (frags.length < 2) { const n = textNode(parts, cb, el, name); return n ? [n] : []; }
        const rg = document.createRange(), per = frags.map(() => []);
        for (const p of parts) {
          if (!p.node) { per[per.length - 1].push(p); continue; }
          let cur = -1, buf = '';
          const flush = () => { if (buf && cur >= 0) per[cur].push({ text: buf, style: p.style }); buf = ''; };
          const raw = p.node.data; let j = 0;
          for (let i = 0; i < raw.length; i++) {
            rg.setStart(p.node, i); rg.setEnd(p.node, i + 1); const b = rg.getClientRects()[0];
            let k = cur; if (b && b.width) { const bx = rel(b); k = frags.findIndex(f => bx.x + bx.w / 2 >= f.x - 1 && bx.x + bx.w / 2 <= f.x + f.w + 1 && bx.y + bx.h / 2 >= f.y - 1 && bx.y + bx.h / 2 <= f.y + f.h + 1); if (k < 0) k = cur; }
            if (k !== cur) { flush(); cur = k; }
            buf += /\s/.test(raw[i]) ? ' ' : raw[i];
          }
          flush();
        }
        return per.map((ps, i) => { ps = ps.map(q => ({ ...q, text: q.text.replace(/\s+/g, ' ') })); if (ps.length) { ps[0].text = ps[0].text.replace(/^ /, ''); ps[ps.length - 1].text = ps[ps.length - 1].text.replace(/ $/, ''); }
          const f = frags[i], cs = getComputedStyle(el); return textNode(ps, { x: f.x + px(cs.paddingLeft), y: f.y, w: f.w - px(cs.paddingLeft) - px(cs.paddingRight), h: f.h }, el, name); }).filter(Boolean);
      }
      function anonText(tn) {
        const rg = document.createRange(); rg.selectNodeContents(tn);
        const b = rg.getBoundingClientRect(); if (!b.width) return null;
        const r = rel(b), st = runStyle(tn.parentElement), lines = new Set([...rg.getClientRects()].map(q => Math.round(q.top))).size;
        let t = tn.data.replace(/\s+/g, ' ').trim(); if (st.upper) t = t.toUpperCase();
        const n = textNode([{ text: t, style: st }], r, tn.parentElement); if (n) n.autoW = lines <= 1; return n;
      }
      function poly(el, r, cp, fill, name) {
        const m = cp.match(/polygon\((.*)\)/); if (!m) return null;
        // each point is "x y"; either may be calc(100% - 6px)
        const val = (v, size) => { v = v.replace(/^calc\((.*)\)$/, '$1').replace(/(-?[\d.]+)%/g, (q, n) => n / 100 * size).replace(/px/g, '');
          return /^[\d.\s+\-*/()e]+$/.test(v) ? Function('return (' + v + ')')() : px(v); };
        const pts = m[1].split(/,(?![^(]*\))/).map(p => p.trim().match(/calc\([^)]*\)|\S+/g).map((v, i) => val(v, i ? r.h : r.w)));
        return { t: 'poly', name, ...r, pts: pts.map(([x, y]) => [R2(x), R2(y)]), fill };
      }
      function pseudo(el, which, er) {
        const cs = getComputedStyle(el, which); if (!cs.content || cs.content === 'none' || cs.content === 'normal' || cs.display === 'none') return null;
        const w = px(cs.width), h = px(cs.height), ecs = getComputedStyle(el);
        const ox = er.x + px(ecs.borderLeftWidth), oy = er.y + px(ecs.borderTopWidth), pw = er.w - px(ecs.borderLeftWidth) - px(ecs.borderRightWidth), ph = er.h - px(ecs.borderTopWidth) - px(ecs.borderBottomWidth);
        const x = cs.left !== 'auto' ? ox + px(cs.left) : cs.right !== 'auto' ? ox + pw - px(cs.right) - w : ox;
        const y = cs.top !== 'auto' ? oy + px(cs.top) : cs.bottom !== 'auto' ? oy + ph - px(cs.bottom) - h : oy;
        const r = { x: R2(x), y: R2(y), w: R2(w), h: R2(h) }, txt = cs.content.replace(/^["']|["']$/g, '');
        const nm = nameOf(el) + (which === '::before' ? ' mark' : ' mark 2');
        let n;
        if (txt) { const st = { family: fam(cs.fontFamily), weight: +cs.fontWeight || 400, italic: false, size: px(cs.fontSize), lh: px(cs.lineHeight) || px(cs.fontSize) * 1.2, ls: 0, color: rgba(cs.color), underline: false };
          n = { t: 'text', name: nm, ...r, chars: txt, runs: [{ s: 0, e: txt.length, ...st }], align: 'LEFT', autoW: true }; }
        else { const fill = rgba(cs.backgroundColor); if (!fill || w < .5 || h < .5) return null;
          n = cs.clipPath && cs.clipPath !== 'none' ? poly(el, r, cs.clipPath, fill, /notch/i.test(nm) || h > 3 * w ? 'Notch' : nm) : { t: 'frame', name: nm, ...r, fill, kids: [] }; }
        if (n) { n.abs = cs.position === 'absolute' || cs.position === 'fixed'; n.z = parseInt(cs.zIndex) || 0; }
        return n;
      }

      function el2node(el) {
        const n = el2node_(el), z = el.nodeType === 1 ? parseInt(getComputedStyle(el).zIndex) || 0 : 0;
        if (n) [].concat(n).forEach(k => { if (k.z == null) k.z = z; });
        return n;
      }
      function el2node_(el) {
        if (el.nodeType !== 1 || skip(el) || !visible(el)) return null;
        const tag = el.tagName.toLowerCase(), r = rectOf(el), cs = getComputedStyle(el);
        const abs = cs.position === 'absolute' || cs.position === 'fixed';
        if (tag === 'svg') {
          if (r.w < .5 || r.h < .5) return null;
          const c = el.cloneNode(true), color = getComputedStyle(el).color;
          c.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); c.setAttribute('width', r.w); c.setAttribute('height', r.h);
          let s = new XMLSerializer().serializeToString(c).replace(/currentColor/g, color);
          if (!/fill=/.test(s.slice(0, s.indexOf('>')))) s = s.replace('<svg', `<svg fill="${color}"`);
          return { t: 'svg', name: nameOf(el.parentElement && el.parentElement.classList.contains('page-logo') ? el.parentElement : el, /logo/i.test(el.parentElement && el.parentElement.className) ? 'Logo' : 'Icon'), ...r, svg: s, abs };
        }
        if (tag === 'img') {
          if (!el.naturalWidth || r.w < .5) return null;
          return { t: 'image', name: el.alt ? 'Photo · ' + el.alt.slice(0, 40) : 'Photo', ...r, ...imgBox(el, r), src: imageData(el, r.w, r.h), abs };
        }
        const fill = rgba(cs.backgroundColor);
        const sides = ['Top', 'Right', 'Bottom', 'Left'].map(s => cs['border' + s + 'Style'] !== 'none' ? px(cs['border' + s + 'Width']) : 0);
        const stroke = sides.some(Boolean) ? { color: rgba(cs['border' + ['Top', 'Right', 'Bottom', 'Left'][sides.findIndex(Boolean)] + 'Color']), w: sides } : null;
        const clipPoly = cs.clipPath && cs.clipPath !== 'none' && fill && !el.children.length ? poly(el, r, cs.clipPath, fill, /notch/i.test(el.className) ? 'Notch' : nameOf(el)) : null;
        if (clipPoly) { clipPoly.abs = abs; return clipPoly; }

        let kids = [];
        const before = pseudo(el, '::before', r); if (before) kids.push(before);
        if (hasText(el) && inlineOnly(el) && el.children.length === [...el.children].filter(c => getComputedStyle(c).display === 'inline').length) {
          const tb = textBlocks(el, null);
          if (!fill && !stroke && !kids.length && !pseudo(el, '::after', r)) { tb.forEach(t => { t.abs = abs; }); return tb.length === 1 ? tb[0] : tb.length ? tb : null; }
          kids.push(...tb);
        } else {
          for (const c of el.childNodes) {
            if (c.nodeType === 3) { if (/\S/.test(c.data)) { const t = anonText(c); if (t) kids.push(t); } }
            else { const n = el2node(c); if (Array.isArray(n)) kids.push(...n); else if (n) kids.push(n); }
          }
        }
        const after = pseudo(el, '::after', r); if (after) kids.push(after);
        kids = kids.filter(Boolean); kids.forEach((k, i) => { k.o = i; });
        const radius = px(cs.borderTopLeftRadius), clip = cs.overflow === 'hidden' || cs.overflow === 'clip';
        const plain = !fill && !stroke && !radius;
        if (!kids.length && plain) return null;
        // a wrapper that adds nothing: hand back its only child
        if (plain && !clip && kids.length === 1 && !kids[0].abs) { const k = kids[0]; if (el.dataset.name) k.name = el.dataset.name; if (abs) k.abs = true; return k; }
        return layout({ t: 'frame', name: nameOf(el), ...r, fill, stroke, radius, clip, kids, abs, pad: ['Top', 'Right', 'Bottom', 'Left'].map(s => R2(px(cs['padding' + s]) + px(cs['border' + s + 'Width']))), row: /row/.test(cs.flexDirection) && /flex/.test(cs.display) });
      }

      /* ---------- auto layout inference ---------- */
      const bottom = k => k.y + k.h, right = k => k.x + k.w;
      const stacks = (ks, a) => { const s = [...ks].sort((p, q) => p[a] - q[a]); for (let i = 1; i < s.length; i++) if (s[i][a] < (a === 'y' ? bottom(s[i - 1]) : right(s[i - 1])) - 1) return null; return s; };
      function groups(ks, a) {  // cluster by overlap along an axis (rows: a='y', columns: a='x')
        const s = [...ks].sort((p, q) => p[a] - q[a]), out = [];
        for (const k of s) { const g = out[out.length - 1], end = g && Math.max(...g.map(q => a === 'y' ? bottom(q) : right(q)));
          if (g && k[a] < end - 1) g.push(k); else out.push([k]); }
        return out;
      }
      function paintOrder(flowItems, absItems, at) {
        const all = [...flowItems.map((k, i) => ({ k, z: 0, o: at + i / 1e4 })), ...absItems.map(k => ({ k, z: k.z || 0, o: k.o == null ? 0 : k.o }))];
        return all.sort((a, b) => a.z - b.z || a.o - b.o).map(a => a.k);
      }
      function box(ks) { const x = Math.min(...ks.map(k => k.x)), y = Math.min(...ks.map(k => k.y)); return { x, y, w: R2(Math.max(...ks.map(right)) - x), h: R2(Math.max(...ks.map(bottom)) - y) }; }
      function layout(f) {
        const inner = { x: f.x + f.pad[3], y: f.y + f.pad[0], w: f.w - f.pad[1] - f.pad[3], h: f.h - f.pad[0] - f.pad[2] };
        // bleeds (outside the padding box) and empty boxes keep their exact positions
        for (const k of f.kids) if (!k.abs && (k.x < inner.x - .5 || k.y < inner.y - .5 || right(k) > right(inner) + .5 || (f.al === undefined && !f.synthetic && bottom(k) > bottom(inner) + 1) || k.w < .5 || k.h < .5)) k.abs = true;
        const flow = f.kids.filter(k => !k.abs);
        if (!flow.length) return f;
        let dir = null, seq = null;
        const v = stacks(flow, 'y'), h = stacks(flow, 'x');
        if (h && (f.row || !v)) { dir = 'H'; seq = h; } else if (v) { dir = 'V'; seq = v; }
        else {
          const rows = groups(flow, 'y'), cols = groups(flow, 'x');
          const synth = (g, d) => g.length === 1 ? g[0] : layout({ t: 'frame', name: d === 'H' ? 'Row' : 'Column', ...box(g), fill: null, stroke: null, radius: 0, clip: false, kids: g, pad: [0, 0, 0, 0], row: d === 'H', synthetic: true });
          if (rows.length > 1 && rows.every(g => stacks(g, 'x'))) { dir = 'V'; seq = rows.map(g => synth(g, 'H')); }
          else if (cols.length > 1 && cols.every(g => stacks(g, 'y'))) { dir = 'H'; seq = cols.map(g => synth(g, 'V')); }
          else return f;   // overlapping artwork: keep absolute positions
          f.kids = paintOrder(seq, f.kids.filter(k => k.abs), Math.min(...flow.map(k => k.o == null ? 0 : k.o)));
        }
        if (f.synthetic) { f.pad = [0, 0, 0, 0]; inner.x = f.x; inner.y = f.y; inner.w = f.w; inner.h = f.h; }
        const A = dir === 'V' ? 'y' : 'x', B = dir === 'V' ? 'x' : 'y', LEN = dir === 'V' ? 'h' : 'w', CROSS = dir === 'V' ? 'w' : 'h';
        const end = k => k[A] + k[LEN];
        // spacing: one gap if they are all equal, otherwise spacers keep the designed rhythm
        const gaps = seq.slice(1).map((k, i) => Math.max(0, R2(k[A] - end(seq[i]))));
        const same = gaps.every(g => Math.abs(g - gaps[0]) < .6);
        const lead = R2(seq[0][A] - inner[A]);
        const items = [];
        if (lead > .6) items.push({ t: 'spacer', name: 'Spacer', size: lead, dir });
        seq.forEach((k, i) => {
          if (i && !same && gaps[i - 1] > .6) items.push({ t: 'spacer', name: 'Spacer', size: gaps[i - 1], dir });
          const off = R2(k[B] - inner[B]);
          let item = k;
          if (off > .6) item = { t: 'frame', name: 'Inset', x: inner.x, y: inner.y, w: 0, h: 0, fill: null, kids: [k], pad: dir === 'V' ? [0, 0, 0, off] : [off, 0, 0, 0], al: { dir: dir === 'V' ? 'H' : 'V', gap: 0, hug: true }, fillCross: true, [A]: k[A], [LEN]: k[LEN] };
          if (Math.abs(k[CROSS] - inner[CROSS]) < 1) k.fillCross = true;
          items.push(item);
        });
        const used = R2(seq.reduce((s, k) => s + k[LEN], 0) + (same ? (gaps[0] || 0) * gaps.length : gaps.reduce((s, g) => s + (g > .6 ? g : 0), 0)) + Math.max(0, lead));
        // equal-width columns that fill the row stretch with it (responsive grids)
        if (dir === 'H' && seq.length > 1 && seq.every(k => Math.abs(k.w - seq[0].w) < 1) && Math.abs(used - inner.w) < 2) seq.forEach(k => { k.fillMain = true; });
        f.al = { dir, gap: same ? (gaps[0] || 0) : 0, hug: Math.abs(used - inner[LEN]) < 1.5 };
        f.kids = paintOrder(items, f.kids.filter(k => k.abs), Math.min(...flow.map(k => k.o == null ? 0 : k.o)));
        return f;
      }

      const kids = [...ab.children].map(el2node).flat().filter(Boolean);
      const root = { t: 'frame', name: ab.dataset.name || 'Artboard', x: 0, y: 0, w: R2(ab.offsetWidth), h: R2(ab.offsetHeight), fill: rgba(getComputedStyle(ab).backgroundColor) || { r: 1, g: 1, b: 1, a: 1 }, clip: true, kids, pad: [0, 0, 0, 0], root: true };
      // white papers: the page box fills the artboard, so the page itself becomes the top frame
      if (kids.length === 1 && kids[0].t === 'frame' && Math.abs(kids[0].w - root.w) < 1 && Math.abs(kids[0].h - root.h) < 1) {
        let k = kids[0];
        while (k.kids && k.kids.length === 1 && k.kids[0].t === 'frame' && Math.abs(k.kids[0].w - root.w) < 1 && Math.abs(k.kids[0].h - root.h) < 1) k = k.kids[0];
        Object.assign(k, { name: root.name, x: 0, y: 0, abs: false, root: true, clip: true }); if (k.al) k.al.hug = false;
        return JSON.stringify({ sonimFigma: 1, version: 1, root: k }); }
      const out = layout(root); out.al && (out.al.hug = false);
      return JSON.stringify({ sonimFigma: 1, version: 1, root: out });
    });
  }
  window.sonimFigma = { toFigma };
})();
