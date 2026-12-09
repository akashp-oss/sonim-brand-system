from gen import *
import json, re

# Client-made social posts, finished in Figma (NEXA file, page "Sonim assets", section "Social media", 3854:3), 2026-12-01.
# Rebuilt layer for layer from the Figma file so every post is editable here and in Copy SVG / the Figma import view:
#   * text is live, in the font, size, line height, letter spacing and colour set in Figma (figma/layers_*.json,
#     read from the file with the Figma plugin API); lines that sit together are auto layout stacks (figma/stacks.json)
#   * photos and product shots are separate image layers (img/fg_<node>.*), cropped to the post
#   * notches, icons, swipe cue and the Verizon logo are the Figma vectors (figma/svg/); the Sonim logo is the library lockup
# Reference masters (the Figma renders): reference/figma-final/<section>/.
# The Figma file also uses Inter, Arial, Roboto and Alumni Sans; brand rule is Akzidenz-Grotesk Pro only, so every
# family maps to Akzidenz (Regular 400, Bold/Extra Bold 700).
FG = ROOT / 'library/src/figma'
LAYERS = {**json.load(open(FG / 'layers_radio.json')), **json.load(open(FG / 'layers_xp.json'))}
ASSETS = json.load(open(FG / 'assets.json'))
STACKS = json.load(open(FG / 'stacks.json')) if (FG / 'stacks.json').exists() else {}

FAMILY = {k: "'Akzidenz-Grotesk Pro',sans-serif" for k in ('Akzidenz-Grotesk Pro', 'Inter', 'Roboto', 'Alumni Sans', 'Arial')}
WEIGHT = {'Regular': 400, 'Bold': 700, 'Extra Bold': 700, 'ExtraBold': 700}
# Akzidenz is wider than the narrower families the Figma file used; scale those segments so the
# Figma line breaks hold (ratios measured: Roboto ~0.9, Alumni Sans digits ~0.6, letters ~1.0).
def _fit(txt, fam):
    if fam == 'Roboto': return 0.9
    if fam == 'Alumni Sans': return 0.6 if txt.strip().replace('G', '').isdigit() else 0.96
    return 1.0

def _lh(v, fs):
    if v == 'a': return 'normal'
    if isinstance(v, str) and v.endswith('%'): return f'{round(fs * float(v[:-1]) / 100, 2)}px'
    return f'{v}px'
def _ls(v):
    if isinstance(v, str) and v.endswith('%'): return None if float(v[:-1]) == 0 else f'{float(v[:-1]) / 100:.3f}em'
    return f'{v}px' if v else None
def _seg_style(sg, auto_lh=None):
    txt, fam, sty, fs, lh, ls, col = sg[:7]
    fs = fs * _fit(txt, fam)
    return {'font-family': FAMILY[fam], 'font-weight': str(WEIGHT[sty]), 'font-size': px(round(fs, 2)),
            'line-height': f'{auto_lh}px' if lh == 'a' and auto_lh else _lh(lh, fs),
            'letter-spacing': _ls(ls), 'color': col}

def ftext(u, pos=True):
    segs = [sg for sg in u['s'] if sg[0].strip() or '\n' in sg[0].rstrip(' ')]
    segs[-1] = [segs[-1][0].rstrip('\n ')] + segs[-1][1:]
    # Figma "auto" line height comes from the font's own metrics: take it from the Figma box (height / lines)
    fs0 = max(sg[3] for sg in segs); n = max(1, round(u['b'][3] / (fs0 * 1.2)))
    auto = round(u['b'][3] / n, 2) if u['ar'] in ('WIDTH_AND_HEIGHT', 'HEIGHT') else None
    base = _seg_style(segs[0], auto)
    if u.get('lhpx'): base['line-height'] = f"{u['lhpx']}px"
    s = dict(base)
    if pos: s.update({'left': px(u['b'][0]), 'top': px(u['b'][1])})
    if u['ar'] == 'WIDTH_AND_HEIGHT' and u.get('al') == 'CENTER':     # hugging, centred: centre on the same axis, room to spare
        s['width'] = px(u['b'][2] + 80); s['white-space'] = 'nowrap'
        if pos: s['left'] = px(u['b'][0] - 40)
    elif u['ar'] == 'WIDTH_AND_HEIGHT': s['white-space'] = 'nowrap'
    else: s['width'] = px(u['b'][2] + 2); s['white-space'] = 'pre-line'
    if u.get('glow'): s['text-shadow'] = f"0 0 {u['glow'][0]}px {u['glow'][1]}"
    if u.get('al') == 'CENTER': s['text-align'] = 'center'
    if u.get('al') == 'RIGHT': s['text-align'] = 'right'
    parts = []
    for sg in segs:
        st_ = {k: v for k, v in _seg_style(sg, auto).items() if v != base.get(k) and not (k == 'line-height' and u.get('lhpx'))}
        t = esc(sg[0])
        parts.append(f'<span data-name="Run" style="{st(st_)}">{t}</span>' if st_ else t)
    return f'<div class="tx{" abs" if pos else ""}" data-name="{esc(u.get("p", "Text"))}" data-fid="{u["id"]}" style="{st(s)}">{"".join(parts)}</div>'

_n = [0]
def vector(key, name, l, t, w=None, h=None, recolor=None):
    s = open(FG / 'svg' / f'{key}.svg').read()
    vw, vh = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups()
    inner = s.split('>', 1)[1].rsplit('</svg>', 1)[0]
    body, _, defs = inner.partition('<defs>')
    body = re.sub(r'<rect width="[\d.]+" height="[\d.]+" transform="translate\([^"]*\)" fill="[^"]*"/>', '', body)   # parent frame fills
    inner = body + (_ + defs if _ else '')
    inner = re.sub(r'(<(?:g|path|rect)) id="[^"]*"', r'\1', inner)     # layer ids off; defs ids stay (made unique below)
    _n[0] += 1; p = f'f{_n[0]}_'
    inner = re.sub(r'(clip|mask|paint)(\d+_\d+_\d+)', lambda m: p + m.group(1) + m.group(2), inner)   # ids unique per copy
    if recolor:
        for a, b in recolor.items(): inner = inner.replace(a, b)
    w = w or float(vw); h = h or float(vh)
    root_fill = re.search(r'<svg[^>]*?fill="([^"]*)"', s)
    return (f'<svg data-name="{esc(name)}" class="abs" width="{w}" height="{h}" viewBox="0 0 {vw} {vh}" preserveAspectRatio="none" '
            f'{"fill=" + chr(34) + root_fill.group(1) + chr(34) + " " if root_fill else ""}'
            f'style="left:{l}px;top:{t}px;overflow:visible">{inner}</svg>')

def image(u):
    key, l, t, w, h = ASSETS[u['id']]
    is_png = (ROOT / 'library/src/img' / f'{key}.png').exists()
    return (cutout if is_png else photo)(u.get('nm', 'Image'), key, l, t, w, h)

# vectors used on more than one post: exported once, placed at each copy's box (offset = render bounds - box)
SWIPE = ('5175_40', 0, -2)
VKEY = {'Notch 2': '5197_43', 'Swipe cue': '5175_40'}

def poster(aid, W, H, dark=False):
    out, bg = [], WHITE
    units = LAYERS[aid]
    stacks = {tuple(g['ids']): g for g in STACKS.get(aid, [])}
    in_stack = {i: g for g in STACKS.get(aid, []) for i in g['ids']}
    done = set()
    for u in units:
        k, b = u['k'], u.get('b')
        if k == 'BG':
            bg = u.get('f') or bg; continue
        if k == 'V' and u['nm'] == 'Background' and b[2] >= W - 2:
            bg = u['f']; continue
        if k == 'T':
            if u['id'] in in_stack:
                g = in_stack[u['id']]
                if g['ids'][0] in done: continue
                byid = {x['id']: x for x in units if 'id' in x}
                items = []
                for n, i in enumerate(g['ids']):
                    x = byid[i]; done.add(i)
                    el = ftext(x, pos=False) if x['k'] == 'T' else verizon(x, inline=True)
                    dy = g.get('dy', [0, 0])[n] if g.get('row') else 0
                    if dy: el = el.replace(' style="', f' style="margin-top:{dy}px;', 1)
                    items.append(el)
                direction = {'flex-direction': 'row', 'align-items': 'flex-start'} if g.get('row') else {}
                out.append(stack(g.get('name', 'Text stack'), items, l=g['l'], t=g['t'], gap=g['gap'], style=direction))
                continue
            out.append(ftext(u)); continue
        if k in ('VZ', 'V') and u.get('id') in in_stack:
            continue
        if k == 'VZ':
            out.append(verizon(u)); continue
        if k == 'I': out.append(image(u)); continue
        if k in ('L', 'LI'):
            col = u.get('c') or ('#FFFFFF' if dark else BLACK)
            if k == 'LI': col = '#FFFFFF' if dark else BLACK
            out.append(logo(b[2], col.upper() if col.startswith('#') else col, l=b[0], t=b[1])); continue
        if k == 'R':
            sty = {'border-radius': px(u['cr'])} if u.get('cr') else None
            out.append(fill(u.get('nm', 'Shape'), u['f'], l=b[0], t=b[1], w=b[2], h=b[3], style=sty)); continue
        if k == 'V': out.append(shape_v(aid, u, W, H, dark))
    return bg, ''.join(out)

def verizon(u, inline=False):
    b = u['b']; key = '3862_11194' if b[2] / b[3] > 4.4 else '3862_11305'
    s = vector(key, 'Verizon logo', b[0], b[1], b[2], round(b[2] * (31 / 136 if key == '3862_11194' else 42 / 189), 1)).replace('<svg ', f'<svg data-fid="{u["id"]}" ', 1)
    if inline:
        s = s.replace(' class="abs"', '', 1).replace(f'left:{b[0]}px;top:{b[1]}px;', 'flex:none;')
    return s

def shape_v(aid, u, W, H, dark):
    nm, b, f = u['nm'], u['b'], u.get('f')
    if nm in ('artboard',): return ''
    if nm == 'Swipe cue':
        col = '#FFFFFF' if aid in ('rr-car-4',) else None
        return vector('5175_40', 'Swipe cue', b[0], b[1] - 2, recolor={'#CF102D': col} if col else None)
    if nm == 'Notch 2':
        if b[2] > b[3]: return vector('5197_43', 'Notch', b[0], b[1])
        return vector('5175_251', 'Notch', b[0], b[1])
    if nm == 'Notch' and b[3] > b[2]: return vector('5190_1967', 'Notch', b[0], b[1])
    if nm == 'Notch': return vector('5184_1465', 'Notch', b[0], b[1])
    if nm == 'Icon': return vector(u['id'].replace(':', '_'), 'Icon', b[0], b[1])
    if nm == 'Red shape': return fill('Red panel', f, l=0, t=0, w=W, h=944)
    if nm == 'Expanded Notch (rotated)': return fill('Fact panel', f, l=0, t=b[1], w=W, h=H - b[1])
    if nm in ('Progress track', 'Progress'): return fill(nm, f, l=b[0], t=b[1], w=b[2], h=b[3], style={'border-radius': '9px'})
    if nm == 'Verdict tag': return fill(nm, f, l=b[0], t=b[1], w=b[2], h=b[3])
    if nm == 'Verizon': return verizon(u)
    if nm == 'Sonim wordmark':
        key = '3855_233' if aid == 'xp3-hand-logo' else '3855_284'
        return vector(key, 'Sonim logo', b[0], b[1], b[2], b[3])
    if nm == 'Panel': return vector('4013_289', 'Panel', b[0], b[1])
    if nm in ('Page_5', 'Page_3'): return ''
    return ''

F = []
SECTION_META_EXTRA = [
    ('xp3', 'XP3plus 5G · Verizon launch', 'Client finals from Figma, editable: landscape posts, the "OG flip" series, squares, portraits and a story. Variants sit side by side.'),
    ('xp5s', 'XP5plus 5G · social', 'Client finals from Figma: Verizon posts, the Reddit user-review post and the homepage banner.'),
    ('xppt', 'XP Pro Thermal · launch', 'Client final from Figma: launch banner.'),
    ('moments', 'Moments', 'Client finals from Figma: remembrance and appreciation posts.'),
]
DARK = {'xp3-flip-dark-closed', 'xp3-flip-dark-open', 'xp5s-count-on', 'xp3-og-1', 'xp3-og-2', 'xp3-og-3', 'xp3-og-4', 'xp5s-powerful',
        'xp3-hand-dark', 'xp3-enterprise', 'xp3-job', 'xp3-sq-3', 'xp3-story'}
EDITABLE = [
    ('xp3', 'xp3-flip-dark-closed', 'Go-anywhere flip · dark, closed', 986, 660),
    ('xp3', 'xp3-flip-dark-open', 'Go-anywhere flip · dark, open', 986, 660),
    ('xp3', 'xp3-flip-light-closed', 'Go-anywhere flip · light, closed', 986, 660),
    ('xp3', 'xp3-flip-light-open', 'Go-anywhere flip · light, open', 986, 660),
    ('xp3', 'xp3-og-photo', 'OG flip for enterprise · photo', 986, 660),
    ('xp3', 'xp3-og-1', 'OG flip for enterprise · 5G, open', 986, 660),
    ('xp3', 'xp3-og-2', 'OG flip for enterprise · 5G, angled', 986, 660),
    ('xp3', 'xp3-og-3', 'OG flip for enterprise · keypad left', 986, 660),
    ('xp3', 'xp3-og-4', 'OG flip for enterprise · keypad right', 986, 660),
    ('xp3', 'xp3-sq-1', 'XP3plus 5G · square, light', 1080, 1080),
    ('xp3', 'xp3-sq-2', 'XP3plus 5G · square, light, logo', 1080, 1080),
    ('xp3', 'xp3-sq-3', 'XP3plus 5G · square, black', 1080, 1080),
    ('xp3', 'xp3-hand-light', 'XP3plus 5G · hand, light', 1080, 1080),
    ('xp3', 'xp3-hand-dark', 'XP3plus 5G · hand, dark', 1080, 1080),
    ('xp3', 'xp3-hand-logo', 'XP3plus 5G · hand, logo lockup', 1080, 1080),
    ('xp3', 'xp3-enterprise', 'Built for enterprise · portrait', 660, 988),
    ('xp3', 'xp3-job', 'Built for the job · portrait', 660, 986),
    ('xp3', 'xp3-story', 'XP3 Plus 5G · story', 1080, 1920),
    ('xp5s', 'xp5s-count-on', 'Count on staying connected', 988, 660),
    ('xp5s', 'xp5s-powerful', 'Powerful connectivity just got an upgrade', 988, 660),
]
FLAT = [   # single bitmaps in the Figma file itself (no layers to rebuild)
    ('xp5s', 'xp5s-web', 'Powerful connectivity · homepage banner (website screenshot)', 1897, 817),
    ('xppt', 'xppt-banner', 'The all-new XP Pro Thermal 5G smartphone', 1200, 563),
    ('moments', 'mo-911', 'We serve those who serve us · 9/11', 1080, 1076),
    ('moments', 'mo-firefighter', 'Firefighter Appreciation Month', 989, 660),
]
def fmt(w, h):
    return 'story' if h > w * 1.6 else 'post' if abs(w - h) < 40 or h > w else 'land'
def editable(sec, aid, name, w, h, use='Figma final, editable'):
    bg, inner = poster(aid, w, h, aid in DARK)
    return (sec, artboard(aid, name, w, h, bg, inner, use, fmt(w, h), client=True))
for sec, aid, name, w, h in EDITABLE:
    F.append(editable(sec, aid, name, w, h))
    if aid == 'xp5s-powerful':
        import templates_reddit
        F.append(('xp5s', templates_reddit.ARTBOARD))
for sec, aid, name, w, h in FLAT:
    F.append((sec, artboard(aid, name, w, h, WHITE, photo('Figma final', 'figma_' + aid.replace('-', '_'), 0, 0, w, h),
                            'Figma final (image)', fmt(w, h))))
