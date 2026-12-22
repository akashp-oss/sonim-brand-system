"""Approved Illustrator white paper (PDF / PDF-compatible .ai) -> editable white paper page source.

    python3 whitepaper/scripts/pdf2html.py <final.pdf> <out.html> <image-prefix> "<title>" [--run "Running head"]
    node    whitepaper/scripts/fit_text.js <out.html>        # second pass: matches every paragraph's line breaks

Use it when the client sends back a finished layout: the page source then reproduces it exactly and stays
editable in the white paper editor, the template library, Copy SVG and the Figma import view.
  * text: live text, one block per paragraph, in the exact size, leading, weight and colour of the PDF;
    Arial runs are set in Akzidenz-Grotesk Pro (brand rule) and #231F20 becomes black
  * plain filled rectangles: editable boxes; every other path (notches, icons, logos, rules): inline SVG vectors,
    clustered into one SVG per object, in the PDF's own paint order
  * photos: separate images, cropped to their clip in the layout, at up to 2x their placed size
Units: the approved files are 816 x 1056 (US Letter at 96 dpi), so 1 PDF unit = 1 px = 0.75 pt. Other page sizes\n(e.g. the 1088 x 612 landscape CSR report) keep the same rule; the page size is written into the output.
"""
import sys, re, html, json, pathlib, argparse
import pymupdf

ap = argparse.ArgumentParser()
ap.add_argument('pdf'); ap.add_argument('out'); ap.add_argument('prefix'); ap.add_argument('title')
ap.add_argument('--run', default='')
a = ap.parse_args()
OUT = pathlib.Path(a.out); IMGDIR = OUT.parent / 'assets/img/final'; IMGDIR.mkdir(parents=True, exist_ok=True)
doc = pymupdf.open(a.pdf)
A, D = 0.89, 0.22                     # Akzidenz-Grotesk Pro ascent / descent (em), measured in Chromium
BLACKS = {'#231f20': '#000000'}
LEAD = {56: 56, 50: 50, 36: 36, 20: 24, 16: 22, 12.5: 18, 12: 18, 9: 12, 8: 10}
ROLE = [(50, 'Display'), (45, 'Stat'), (30, 'Headline'), (18, 'Heading'), (15.5, 'Subhead'), (12, 'Body'), (0, 'Note')]

def hexc(c):
    if isinstance(c, int): s = '#%06x' % c
    else: s = '#%02x%02x%02x' % tuple(round(v * 255) for v in c[:3])
    return BLACKS.get(s, s)
def inter(r, s):
    return [max(r[0], s[0]), max(r[1], s[1]), min(r[2], s[2]), min(r[3], s[3])]
def area(r): return max(0, r[2] - r[0]) * max(0, r[3] - r[1])
f2 = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')

def path_d(items):
    d, cur = [], None
    for it in items:
        k = it[0]
        if k == 'l':
            p, q = it[1], it[2]
            if cur is None or abs(cur.x - p.x) > .01 or abs(cur.y - p.y) > .01: d.append(f'M{f2(p.x)} {f2(p.y)}')
            d.append(f'L{f2(q.x)} {f2(q.y)}'); cur = q
        elif k == 'c':
            p, c1, c2, q = it[1:5]
            if cur is None or abs(cur.x - p.x) > .01 or abs(cur.y - p.y) > .01: d.append(f'M{f2(p.x)} {f2(p.y)}')
            d.append(f'C{f2(c1.x)} {f2(c1.y)} {f2(c2.x)} {f2(c2.y)} {f2(q.x)} {f2(q.y)}'); cur = q
        elif k == 're':
            r = it[1]; d.append(f'M{f2(r.x0)} {f2(r.y0)}H{f2(r.x1)}V{f2(r.y1)}H{f2(r.x0)}Z'); cur = None
        elif k == 'qu':
            q = it[1]; d.append(f'M{f2(q.ul.x)} {f2(q.ul.y)}L{f2(q.ur.x)} {f2(q.ur.y)}L{f2(q.lr.x)} {f2(q.lr.y)}L{f2(q.ll.x)} {f2(q.ll.y)}Z'); cur = None
    return ''.join(d)

def svg_attrs(p):
    s = []
    if p.get('fill') is not None and 'f' in p['type']:
        s.append(f'fill="{hexc(p["fill"])}"')
        if p.get('fill_opacity') not in (None, 1, 1.0): s.append(f'fill-opacity="{f2(p["fill_opacity"])}"')
        if p.get('even_odd'): s.append('fill-rule="evenodd"')
    else: s.append('fill="none"')
    if p.get('color') is not None and 's' in p['type']:
        s.append(f'stroke="{hexc(p["color"])}" stroke-width="{f2(p.get("width") or 1)}"')
        if p.get('stroke_opacity') not in (None, 1, 1.0): s.append(f'stroke-opacity="{f2(p["stroke_opacity"])}"')
        lc = p.get('lineCap'); lc = lc[0] if isinstance(lc, (list, tuple)) else lc
        if lc: s.append(f'stroke-linecap="{["butt", "round", "square"][int(lc)]}"')
        if p.get('dashes') and p['dashes'] not in ('[] 0', '[] 0.0'):
            m = re.match(r'\[([^\]]*)\]', p['dashes']);
            if m and m.group(1).strip(): s.append(f'stroke-dasharray="{m.group(1).strip()}"')
    return ' '.join(s)

def plain_rect(p):
    its = p['items']
    return ('f' == p['type'] and len(its) == 1 and its[0][0] == 're') or \
           ('f' == p['type'] and 3 <= len(its) <= 8 and all(i[0] == 'l' and (abs(i[1].x - i[2].x) < .05 or abs(i[1].y - i[2].y) < .05) for i in its))
def shown_colour(pn, v):
    """The colour a box actually shows (masks and opacity included), or None when the area is not one flat colour."""
    x0, y0, x1, y1 = [round(c * SCALE) for c in v]
    if x1 - x0 < 1 or y1 - y0 < 1: return None
    reg = NOTEXT[pn][y0:y1, x0:x1].reshape(-1, 3)
    if len(reg) > 9 and (x1 - x0) > 4 and (y1 - y0) > 4:      # ignore anti-aliased edges
        reg = NOTEXT[pn][y0 + 1:y1 - 1, x0 + 1:x1 - 1].reshape(-1, 3)
    if np.ptp(reg, axis=0).max() > 24: return None
    m = np.median(reg, axis=0).astype(int)
    return '#%02x%02x%02x' % tuple(m)

import numpy as np
from PIL import Image
SCALE = 2                                      # image pixels per layout px
def _layers_render(strip_images):
    d2 = pymupdf.open(a.pdf)
    for p2 in d2:
        p2.add_redact_annot(p2.rect, fill=False)
        p2.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE if strip_images else pymupdf.PDF_REDACT_IMAGE_NONE,
                            graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    out = []
    for p2 in d2:
        pm = p2.get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE), alpha=False)
        out.append(np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, 3))
    return out
NOTEXT = _layers_render(False)
SCALE, _s = 4, SCALE
ICONS = _layers_render(False)                  # 4x, for masked icons cut from the render
SCALE = _s                 # the page without text: images exactly as composited
NOIMG = _layers_render(True)                   # ... and without images: the difference is where images show
def visible_area(pn, info):
    m = np.abs(NOTEXT[pn].astype(int) - NOIMG[pn].astype(int)).sum(2) > 18
    b = [max(0, info['bbox'][0]), max(0, info['bbox'][1]), min(doc[pn].rect.width, info['bbox'][2]), min(doc[pn].rect.height, info['bbox'][3])]
    sub = m[int(b[1] * SCALE):int(b[3] * SCALE) + 1, int(b[0] * SCALE):int(b[2] * SCALE) + 1]
    if not sub.any(): return None
    ys, xs = np.where(sub); v = [b[0] + xs.min() / SCALE, b[1] + ys.min() / SCALE, b[0] + (xs.max() + 1) / SCALE, b[1] + (ys.max() + 1) / SCALE]
    return [b[k] if abs(v[k] - b[k]) <= 2 else v[k] for k in range(4)]

pages_html, css_extra, report = [], [], []
for pn, pg in enumerate(doc):
    W, H = pg.rect.width, pg.rect.height
    drawings = pg.get_drawings(extended=True)
    log = pg.get_bboxlog()
    # walk the paint log and the drawings together to know each object's clip
    j, stack, layers = 0, [], []
    def eff_clip():
        r = [0, 0, W, H]
        for _, c in stack: r = inter(r, c)
        return r
    def consume(e):
        L = e.get('level', 0)
        while stack and stack[-1][0] >= L: stack.pop()
        if e['type'] == 'clip': stack.append((L, list(e['scissor'])))
    img_infos = pg.get_image_info(xrefs=True); ii = 0
    for kind, rect in log:
        if kind in ('fill-path', 'stroke-path'):
            while j < len(drawings) and drawings[j]['type'] in ('clip', 'group'): consume(drawings[j]); j += 1
            if j >= len(drawings): continue
            p = drawings[j]; j += 1
            L = p.get('level', 0)
            while stack and stack[-1][0] >= L: stack.pop()
            layers.append(('path', p, eff_clip()))
        elif kind == 'fill-image':
            info = img_infos[ii] if ii < len(img_infos) else None; ii += 1
            if not info: continue
            layers.append(('img', info, visible_area(pn, info)))
    # ---- shapes and vectors, in paint order, clustered
    out, clusters, n_img = [], [], 0
    def masked(cl):
        # Illustrator icons drawn through a mask: black and white rectangles around the artwork in the paint list
        rects = [p for p, r, _ in cl if p.get('fill') is not None and len(p['items']) == 1 and p['items'][0][0] == 're']
        return any(tuple(round(c, 2) for c in p['fill'][:3]) in ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)) for p in rects)
    def flush():
        global clusters
        for cl in clusters:
            if masked(cl):
                x0 = min(r[0] for _, r, _ in cl); y0 = min(r[1] for _, r, _ in cl); x1 = max(r[2] for _, r, _ in cl); y1 = max(r[3] for _, r, _ in cl)
                v = [x0, y0, x1, y1]; key = f'{a.prefix}-p{pn + 1}-icon{len(out)}'
                im = Image.fromarray(ICONS[pn][round(v[1] * 4):round(v[3] * 4), round(v[0] * 4):round(v[2] * 4)])
                im.save(IMGDIR / f'{key}.png', optimize=True)
                out.append(f'<img class="ix" data-name="Icon" src="assets/img/final/{key}.png" alt="" style="left:{f2(v[0])}px;top:{f2(v[1])}px;width:{f2(x1 - x0)}px;height:{f2(y1 - y0)}px">')
                continue
            x0 = min(r[0] for _, r, _ in cl); y0 = min(r[1] for _, r, _ in cl); x1 = max(r[2] for _, r, _ in cl); y1 = max(r[3] for _, r, _ in cl)
            pad = 2
            x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
            defs, body = [], []
            for k, (p, r, clip) in enumerate(cl):
                ca = ''
                if clip and (clip[0] > r[0] + .5 or clip[1] > r[1] + .5 or clip[2] < r[2] - .5 or clip[3] < r[3] - .5):
                    cid = f'p{pn + 1}c{len(out)}_{k}'
                    defs.append(f'<clipPath id="{cid}"><rect x="{f2(clip[0])}" y="{f2(clip[1])}" width="{f2(clip[2] - clip[0])}" height="{f2(clip[3] - clip[1])}"/></clipPath>')
                    ca = f' clip-path="url(#{cid})"'
                body.append(f'<path d="{path_d(p["items"])}" {svg_attrs(p)}{ca}/>')
            w, h = x1 - x0, y1 - y0
            name = 'Logo' if len(cl) >= 8 and h < 90 else 'Icon' if w < 90 and h < 90 else 'Shape'
            out.append(f'<svg class="vx" data-name="{name}" style="left:{f2(x0)}px;top:{f2(y0)}px" width="{f2(w)}" height="{f2(h)}" viewBox="{f2(x0)} {f2(y0)} {f2(w)} {f2(h)}">'
                       + (f'<defs>{"".join(defs)}</defs>' if defs else '') + ''.join(body) + '</svg>')
        clusters = []
    for kind, obj, clip in layers:
        if kind == 'path':
            p = obj; r = list(p['rect'])
            if area(inter(r, clip)) <= 0 and (r[2] - r[0]) > 0 and (r[3] - r[1]) > 0: continue
            if plain_rect(p) and p.get('fill') is not None and (r[2] - r[0]) * (r[3] - r[1]) > 40:
                flush()
                v = inter(r, clip)
                col = shown_colour(pn, v)
                bw_ = tuple(round(c, 2) for c in p['fill'][:3]) in ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0))
                if col is None and bw_: continue          # a mask's own black/white rectangle: not something you see
                if col is not None:                       # flat area: the colour it actually shows (masks, opacity)
                    p = dict(p, fill=tuple(int(col[k:k + 2], 16) / 255 for k in (1, 3, 5)), fill_opacity=1)
                op = ''
                name = 'Panel' if area(v) > 20000 else 'Rule' if min(v[2] - v[0], v[3] - v[1]) < 3 else 'Box'
                out.append(f'<div class="bx" data-name="{name}" style="left:{f2(v[0])}px;top:{f2(v[1])}px;width:{f2(v[2] - v[0])}px;height:{f2(v[3] - v[1])}px;background:{hexc(p["fill"])}{op}"></div>')
                continue
            # cluster with the previous path when close by
            if clusters:
                cl = clusters[-1]; cb = [min(x[1][0] for x in cl), min(x[1][1] for x in cl), max(x[1][2] for x in cl), max(x[1][3] for x in cl)]
                near = r[0] < cb[2] + 14 and r[2] > cb[0] - 14 and r[1] < cb[3] + 14 and r[3] > cb[1] - 14
                big = (r[2] - r[0]) * (r[3] - r[1]) > 30000 or (cb[2] - cb[0]) * (cb[3] - cb[1]) > 30000
                if near and not big: cl.append((p, r, clip)); continue
            clusters.append([(p, r, clip)])
        else:
            flush()
            info, vis = obj, clip
            if not vis or area(vis) < 4: continue
            n_img += 1
            vis = [round(v * SCALE) / SCALE for v in vis]
            im = Image.fromarray(NOTEXT[pn][round(vis[1] * SCALE):round(vis[3] * SCALE), round(vis[0] * SCALE):round(vis[2] * SCALE)])
            vw, vh = vis[2] - vis[0], vis[3] - vis[1]
            alpha = False
            key = f'{a.prefix}-p{pn + 1}-{n_img}'
            if alpha: fn = f'{key}.png'; im.save(IMGDIR / fn, optimize=True)
            else: fn = f'{key}.jpg'; im.convert('RGB').save(IMGDIR / fn, quality=86, optimize=True)
            name = 'Photo' if vw * vh > 60000 else 'Image'
            out.append(f'<img class="ix" data-name="{name}" src="assets/img/final/{fn}" alt="" style="left:{f2(vis[0])}px;top:{f2(vis[1])}px;width:{f2(vw)}px;height:{f2(vh)}px">')
    flush()
    # ---- text: one block per paragraph, on top
    blocks = []
    for blk in pg.get_text('rawdict', flags=pymupdf.TEXT_PRESERVE_WHITESPACE)['blocks']:
        if blk['type']: continue
        cur = None
        for ln in blk['lines']:
            for s_ in ln['spans']:
                s_['text'] = ''.join(c['c'] for c in s_['chars'])
                ink = [c for c in s_['chars'] if c['c'].strip()]
                if ink: s_['bbox'] = (ink[0]['bbox'][0], s_['bbox'][1], ink[-1]['bbox'][2], s_['bbox'][3])
                s_['sup'] = bool(ink) and s_['text'].strip().isdigit() and len(s_['text'].strip()) <= 2 \
                    and (s_['bbox'][2] - s_['bbox'][0]) / len(s_['text'].strip()) < s_['size'] * .45
            sp = [s for s in ln['spans'] if s['text'] != '']
            if not any(s['text'].strip() for s in sp): continue
            size = max((s['size'] for s in sp if s['text'].strip() and not s['sup']), default=max(s['size'] for s in sp))
            x0 = min(s['bbox'][0] for s in sp if s['text'].strip()); x1 = max(s['bbox'][2] for s in sp if s['text'].strip())
            base = max(s['origin'][1] for s in sp if s['size'] == size)
            line = {'x0': x0, 'x1': x1, 'base': base, 'size': size, 'spans': sp}
            if cur:
                last = cur['lines'][-1]; gap = base - last['base']
                same = abs(size - cur['lines'][0]['size']) < .3 and 0 < gap < size * 1.95 and abs(x0 - cur['lines'][0]['x0']) < 2.5 \
                    and (len(cur['lines']) < 2 or abs(gap - (cur['lines'][1]['base'] - cur['lines'][0]['base'])) < 1.2)
                if same: cur['lines'].append(line); continue
            cur = {'lines': [line]}; blocks.append(cur)
    def run_style(s, base_size, base_w, base_c):
        w = 700 if 'Bold' in s['font'] else 400; c = hexc(s['color']); st = []
        if w != base_w: st.append(f'font-weight:{w}')
        if c != base_c: st.append(f'color:{c}')
        if abs(s['size'] - base_size) > .3: st.append(f'font-size:{f2(s["size"])}px')
        return ';'.join(st)
    def line_html(ln, base_size, base_w, base_c):
        parts, base = [], ln['base']
        for s in ln['spans']:
            t = html.escape(s['text'])
            if s['sup'] or (s['size'] < base_size * .75 and s['origin'][1] < base - s['size'] * .2 and s['text'].strip()):
                c = hexc(s['color'])
                parts.append(f'<sup class="ref"{" style=" + chr(34) + "color:" + c + chr(34) if c != "#cf102d" else ""}>{t.strip()}</sup>'); continue
            st = run_style(s, base_size, base_w, base_c)
            parts.append(f'<span style="{st}">{t}</span>' if st else t)
        return ''.join(parts).replace('</span><span style="', '</span><span style="')
    imgs_after = []                                  # (index in paint log, visible area) of every image
    for k, (kind, rect) in enumerate(log):
        if kind == 'fill-image': imgs_after.append((k, rect))
    vis_imgs = [(k, l[2]) for k, l in zip([k for k, _ in imgs_after], [l for l in layers if l[0] == 'img']) if l[2]]
    def hidden(bl):
        bx = [min(l['x0'] for l in bl['lines']), bl['lines'][0]['base'] - bl['lines'][0]['size'], max(l['x1'] for l in bl['lines']), bl['lines'][-1]['base']]
        ti = next((k for k, (kind, r) in enumerate(log) if kind == 'fill-text' and area(inter(list(r), bx)) > 0), None)
        return ti is not None and any(k > ti and area(inter(v, bx)) >= .9 * area(bx) for k, v in vis_imgs)
    txt = []
    for bl in blocks:
        if hidden(bl): continue
        ls = bl['lines']; size = ls[0]['size']
        sp0 = max((s for s in ls[0]['spans'] if s['text'].strip()), key=lambda s: len(s['text']))
        bw = 700 if 'Bold' in sp0['font'] else 400; bc = hexc(sp0['color'])
        lead = (ls[1]['base'] - ls[0]['base']) if len(ls) > 1 else LEAD.get(round(size * 2) / 2, round(size * 1.3, 1))
        if bw == 700 and len(ls) == 1 and round(size) == 16: lead = 20
        top = ls[0]['base'] - ((lead - (A + D) * size) / 2 + A * size)
        x0 = min(l['x0'] for l in ls); x1 = max(l['x1'] for l in ls)
        lefts = [l['x0'] for l in ls]; rights = [l['x1'] for l in ls]
        align = 'left'
        if len(ls) > 1 and max(lefts) - min(lefts) > 3:
            if max(rights) - min(rights) < 2: align = 'right'
            elif max(abs((l['x0'] + l['x1']) / 2 - (x0 + x1) / 2) for l in ls) < 2: align = 'center'
        role = next(r for s_, r in ROLE if size >= s_)
        if role == 'Body' and bc == '#cf102d' and bw == 400 and len(ls) == 1: role = 'Label'
        if role == 'Subhead' and bw == 400: role = 'Lead'
        soft = ' '.join(re.sub(r'\s+$', '', line_html(l, size, bw, bc)) for l in ls)
        hard = '<br>'.join(re.sub(r'\s+$', '', line_html(l, size, bw, bc)) for l in ls)
        st = f'left:{f2(x0)}px;top:{f2(top)}px;width:{f2(x1 - x0 + 3)}px;font-size:{f2(size)}px;line-height:{f2(lead)}px;font-weight:{bw};color:{bc}'
        if align != 'left': st += f';text-align:{align}'
        pw = json.dumps([round(l['x1'] - l['x0'], 1) for l in ls])
        txt.append(f'<div class="tx" data-name="{role}" data-lines="{len(ls)}" data-pw="{pw}" data-hard="{html.escape(hard, quote=True)}" style="{st}">{soft}</div>')
    head = f'<div class="run-head"><span>{html.escape(a.run)}</span><span class="folio">/ {pn + 1:02d}</span></div>' if a.run and False else ''
    pages_html.append(f'<section class="page fx" data-src-page="{pn + 1}">\n' + '\n'.join(out) + '\n' + '\n'.join(txt) + '\n</section>')
    report.append((pn + 1, len(out), len(txt), n_img))

STYLE = """
  /* Exact reproduction of the approved layout (generated by scripts/pdf2html.py from the client's final file).
     Every object sits at its position in the final; text is live, in the final's size, leading and colour. */
  .page.fx { padding: 0; }
  .page.fx > * { position: absolute; margin: 0; }
  .page.fx .tx { font-family: var(--font); white-space: normal; }
  .page.fx .vx { overflow: visible; display: block; }
  .page.fx .ix { object-fit: cover; display: block; }
  .page.fx sup.ref { font-size: .68em; line-height: 0; vertical-align: .55em; margin-left: .5px; color: var(--sonim-red); }
"""
PW, PH = doc[0].rect.width, doc[0].rect.height
if (round(PW), round(PH)) != (816, 1056):        # other page sizes (e.g. a landscape report): same 1 unit = 1 px rule
    STYLE += (f'  :root {{ --page-w: {f2(PW * .75)}pt; --page-h: {f2(PH * .75)}pt; }}\n'
              f'  @page {{ size: {f2(PW * .75)}pt {f2(PH * .75)}pt; margin: 0; }}\n')
doc_html = (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{html.escape(a.title)}</title>\n'
            f'<link rel="stylesheet" href="assets/sonim-whitepaper.css">\n'
            f'<!-- GENERATED by whitepaper/scripts/pdf2html.py from {pathlib.Path(a.pdf).name} (client-approved final). '
            f'Edit text in the white paper editor or here; regenerate only from a new approved final. -->\n'
            f'<style>{STYLE}</style>\n</head>\n<body>\n' + '\n\n'.join(pages_html) + '\n</body>\n</html>\n')
OUT.write_text(doc_html)
for p, nv, nt, ni in report: print(f'  page {p}: {nv} shape/vector layers, {nt} text blocks, {ni} images')
