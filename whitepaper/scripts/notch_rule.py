"""Notch-in-image rule for imported finals (pages made by pdf2html.py).

    python3.13 whitepaper/scripts/notch_rule.py whitepaper/src/<file>.html [...]

One notch per page. When a photo touches the page's left edge and is at least notch height + one margin tall
(216 + 60 = 276 px), the page's notch moves into the photo: left edge, white, centred vertically on the photo.
A full-page photo (text set on it) keeps the notch beside the text. Run after pdf2html.py / fit_text.js.
"""
import re, sys

NOTCH = re.compile(r'<svg class="vx" data-name="(?:Shape|Notch)" style="left:(-?[\d.]+)px;top:(-?[\d.]+)px" width="([\d.]+)" height="([\d.]+)"[^>]*>.*?</svg>', re.S)
PHOTO = re.compile(r'<img class="ix" data-name="Photo" [^>]*style="left:(-?[\d.]+)px;top:(-?[\d.]+)px;width:([\d.]+)px;height:([\d.]+)px">')
PAD, NOTCH_H, MARGIN, PAGE_H = 2, 216, 60, 1056

for f in sys.argv[1:]:
    html = open(f).read(); moved = 0
    def page(m):
        global moved
        sec = m.group(0)
        n = next((x for x in NOTCH.finditer(sec) if float(x.group(1)) <= 0 and float(x.group(3)) < 24 and 200 < float(x.group(4)) < 240), None)
        if not n: return sec
        best = None
        for p in PHOTO.finditer(sec):
            l, t, h = float(p.group(1)), float(p.group(2)), float(p.group(4))
            if l > 1 or h >= PAGE_H * .9 or h < NOTCH_H + MARGIN: continue
            if best is None or h > best[1]: best = (t, h, p)
        if not best: return sec
        t, h, p = best
        nh = float(n.group(4)) - 2 * PAD
        top = t + (h - nh) / 2 - PAD
        svg = n.group(0)
        svg = re.sub(r'style="left:(-?[\d.]+)px;top:(-?[\d.]+)px"', f'style="left:\\1px;top:{top:.2f}px"', svg, count=1)
        svg = svg.replace('data-name="Shape"', 'data-name="Notch (in image)"', 1)
        # move the drawing into the svg's new box: shift its viewBox by the same amount
        vb = re.search(r'viewBox="(-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+)"', svg)
        dy = top - float(n.group(2))
        svg = svg.replace(vb.group(0), f'viewBox="{vb.group(1)} {float(vb.group(2)):.2f} {vb.group(3)} {vb.group(4)}"')
        svg = re.sub(r'<path ', f'<path transform="translate(0 {dy:.2f})" ', svg)
        svg = re.sub(r'fill="#[0-9a-fA-F]{6}"', 'fill="#ffffff"', svg)
        sec = sec[:n.start()] + sec[n.end():]
        p = PHOTO.search(sec)                       # re-find the photo after the removal
        p = next(x for x in PHOTO.finditer(sec) if abs(float(x.group(4)) - h) < .01)
        moved += 1
        return sec[:p.end()] + svg + sec[p.end():]
    html = re.sub(r'<section class="page fx".*?</section>', page, html, flags=re.S)
    open(f, 'w').write(html)
    print(f'{f}: notch moved into the photo on {moved} page(s)')
