/* "Word" export for white papers and case studies (UI only).
   toWord(pages, title) -> Blob (.docx): the paper's text in reading order as an editable Word document.
     - headings, lead, body, labels and stats keep their role (Word heading styles, so the navigation pane works);
     - bold / red runs are kept; bullets become Word bullets; photos are placed inline, full text width;
     - Akzidenz-Grotesk Pro is set as the font (Word substitutes it where it is not installed).
   It carries the content, not the page layout: Word can't hold the design's absolute positions and stay editable.
   Uses the docx library (window.docx), bundled into the library page at build time. */
(function () {
  const FONT = 'Akzidenz-Grotesk Pro', RED = 'CF102D', GREY = '515151';
  const visible = el => { const cs = getComputedStyle(el); return cs.display !== 'none' && cs.visibility !== 'hidden' && +cs.opacity !== 0; };
  const hex = c => { const m = String(c).match(/rgba?\(([^)]+)\)/); if (!m) return '000000'; const p = m[1].split(/[ ,/]+/).map(parseFloat);
    return p.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase(); };
  const near = (h, t) => { const a = parseInt(h, 16), b = parseInt(t, 16); return [16, 8, 0].every(s => Math.abs(((a >> s) & 255) - ((b >> s) & 255)) < 24); };

  // text blocks: the innermost elements that hold text and nothing block-level, in document order
  function blocks(page) {
    const out = [];
    (function walk(el) {
      if (el.nodeType !== 1 || !visible(el) || el.closest('svg') || el.classList.contains('frame-tools') || el.classList.contains('guide')) return;
      if (el.tagName === 'IMG') { out.push({ img: el }); return; }
      const kids = [...el.childNodes];
      const blockKid = kids.some(k => k.nodeType === 1 && visible(k) && (k.tagName === 'IMG' || k.tagName === 'svg' || !/^inline/.test(getComputedStyle(k).display) || k.tagName === 'BR' && false));
      if (!blockKid && /\S/.test(el.textContent)) { out.push({ el }); return; }
      for (const k of kids) {
        if (k.nodeType === 3 && /\S/.test(k.data)) out.push({ el: k.parentElement, only: k });
        else if (k.nodeType === 1) walk(k);
      }
    })(page);
    return out;
  }
  function runs(el, only) {
    const R = [], { TextRun } = docx;
    const add = (t, p) => { const cs = getComputedStyle(p); const color = hex(cs.color);
      t = t.replace(/\s+/g, ' '); if (cs.textTransform === 'uppercase') t = t.toUpperCase();
      R.push({ t, bold: +cs.fontWeight >= 600, color: near(color, RED) ? RED : near(color, GREY) ? GREY : near(color, 'FFFFFF') ? '000000' : color, sup: /super|^\d/.test(cs.verticalAlign) && p.tagName === 'SUP' }); };
    if (only) add(only.data, el);
    else (function walk(n) { for (const c of n.childNodes) { if (c.nodeType === 3) add(c.data, c.parentElement); else if (c.nodeType === 1 && visible(c)) { if (c.tagName === 'BR') R.push({ t: '\n' }); else walk(c); } } })(el);
    // trim
    while (R.length && !R[0].t.trim() && R[0].t !== '\n') R.shift();
    if (R.length) R[0].t = R[0].t.replace(/^ /, '');
    while (R.length && !R[R.length - 1].t.trim()) R.pop();
    if (R.length) R[R.length - 1].t = R[R.length - 1].t.replace(/ $/, '');
    return R;
  }
  function role(el, R) {
    const cs = getComputedStyle(el), size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 600 || R.every(r => r.bold || !r.t.trim());
    const red = R.length && R.every(r => r.color === RED || !r.t.trim());
    if (el.closest('li') || el.matches('li')) return 'bullet';
    if (size >= 30 && red && bold) return 'stat';
    if (size >= 44) return 'title';
    if (size >= 30) return 'h1';
    if (size >= 18.5 && bold) return 'h2';
    if (size >= 15 && bold && el.textContent.trim().length < 120) return 'h3';
    if (size >= 15 && bold) return 'lead';
    if (size >= 15) return 'lead';
    if (red && !bold && size < 14) return 'label';
    if (size < 11) return 'note';
    return 'body';
  }
  async function imageRun(img) {
    if (!img.naturalWidth) return null;
    // layout size in CSS px (not the zoomed screen size); pages of a collapsed set are hidden and measure 0 on screen
    const cs = getComputedStyle(img), b = img.getBoundingClientRect();
    const px = v => (v.endsWith('px') ? parseFloat(v) : 0);
    const r = { width: px(cs.width) || b.width, height: px(cs.height) || b.height };
    if (r.width < 120 || r.height < 60) return null;   // icons and logos stay out
    const k = Math.min(1, 1600 / img.naturalWidth), c = document.createElement('canvas');
    c.width = Math.round(img.naturalWidth * k); c.height = Math.round(img.naturalHeight * k);
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
    const png = /png|webp|svg/.test((img.currentSrc || img.src).slice(0, 30)) && img.naturalWidth < 1400;
    const url = png ? c.toDataURL('image/png') : c.toDataURL('image/jpeg', 0.88);
    const bin = atob(url.split(',')[1]), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    // the visible crop's proportions, at most 6.5 in wide
    const w = Math.min(624, Math.round(r.width / 816 * 624 * 1.2)), h = Math.round(w * r.height / r.width);
    return new docx.ImageRun({ type: png ? 'png' : 'jpg', data: u, transformation: { width: w, height: h }, altText: { name: img.alt || 'Photo', description: img.alt || '', title: img.alt || 'Photo' } });
  }

  async function toWord(pages, title) {
    const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Footer, PageNumber } = docx;
    const S = { title: 64, h1: 44, stat: 56, h2: 30, h3: 24, lead: 24, body: 19, label: 19, note: 16, bullet: 19 };
    const kids = [];
    // running heads and footers repeat on most pages: leave them out
    const perPage = pages.map(p => blocks(p).filter(b => !(b.el && b.el.closest('.run-head, .page-logo'))));
    const count = new Map(); perPage.forEach(bs => new Set(bs.filter(b => b.el).map(b => (b.only ? b.only.data : b.el.textContent).trim())).forEach(t => count.set(t, (count.get(t) || 0) + 1)));
    const repeated = t => pages.length >= 3 && t.length < 90 && count.get(t) >= Math.max(3, pages.length / 2);
    for (const bs of perPage) {
      for (const b of bs) {
        if (b.el && repeated((b.only ? b.only.data : b.el.textContent).trim())) continue;
        if (b.img) { const ir = await imageRun(b.img); if (ir) kids.push(new Paragraph({ spacing: { before: 120, after: 160 }, children: [ir] })); continue; }
        const R = runs(b.el, b.only); if (!R.length) continue;
        const text = R.map(r => r.t).join('');
        if (/^©|All rights reserved/.test(text) || /^\/ ?\d+$/.test(text.trim()) || (text.length < 70 && /white paper \/ ?\d+$/i.test(text.trim()))) continue;   // running heads and footers
        const rl = role(b.el, R), sz = S[rl];
        const children = R.map(r => r.t === '\n' ? new TextRun({ break: 1 }) : new TextRun({ text: r.t, font: FONT, size: sz,
          bold: rl === 'stat' || /title|h1|h2|h3/.test(rl) ? true : r.bold, color: rl === 'lead' && r.color === '000000' ? GREY : rl === 'label' ? RED : r.color, superScript: r.sup }));
        const P = { children, spacing: { after: { title: 200, h1: 160, h2: 100, h3: 60, lead: 200, stat: 40, label: 60, note: 80 }[rl] || 140, before: { h1: 360, h2: 240, h3: 160, title: 120 }[rl] || 0, line: rl === 'body' || rl === 'bullet' ? 288 : undefined } };
        if (rl === 'title') P.heading = HeadingLevel.TITLE;
        if (rl === 'h1') P.heading = HeadingLevel.HEADING_1;
        if (rl === 'h2') P.heading = HeadingLevel.HEADING_2;
        if (rl === 'h3') P.heading = HeadingLevel.HEADING_3;
        if (rl === 'bullet') P.numbering = { reference: 'bul', level: 0 };
        kids.push(new Paragraph(P));
      }
    }
    const hs = (size, color) => ({ run: { font: FONT, size, bold: true, color: color || '000000' }, paragraph: { keepNext: true } });
    const doc = new Document({
      title, creator: 'Sonim brand template library',
      styles: { default: { document: { run: { font: FONT, size: 19 } } },
        paragraphStyles: [
          { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal', ...hs(64) },
          { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hs(44) },
          { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hs(30) },
          { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...hs(24) }] },
      numbering: { config: [{ reference: 'bul', levels: [{ level: 0, format: 'bullet', text: '▪', alignment: AlignmentType.LEFT,
        style: { run: { color: RED }, paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
      sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } },
        footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
          new TextRun({ text: '© 2026. Sonim, a NEXA company. All rights reserved. / ', font: FONT, size: 16, color: GREY }),
          new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: GREY })] })] }) },
        children: kids }] });
    return Packer.toBlob(doc);
  }
  window.sonimWord = { toWord };
})();
