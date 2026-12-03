from gen import *
import re, base64

# White papers built from the white paper source (whitepaper/src/*.html + assets/sonim-whitepaper.css) are shown in
# the library page for page, so the library, the PDF and the editor can never differ. Each <section class="page">
# becomes one 816 x 1056 artboard; the white paper stylesheet is scoped to `.ab .wpdoc` (more specific than any
# library rule) and library-only properties are reset first. Images become library data-img keys.
WP = ROOT / 'whitepaper/src'
LOGO = open(ROOT / 'brand/logo/sonim-nexa-lockup.svg').read()
ICONS_ALL = json.load(open(ROOT / 'brand/icons/all.json'))
EXTRA_IMG = {}

def _scope_css(css, S='.ab .wpdoc'):
    css = re.sub(r'@font-face\s*{[^}]*}', '', css)          # the library embeds the fonts itself
    css = re.sub(r'@page\s*{[^}]*}', '', css)
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out, i = [], 0
    while i < len(css):
        j = css.find('{', i)
        if j < 0: break
        head = css[i:j].strip()
        if head.startswith('@media'):                          # scope the rules inside, keep the query
            depth, k = 1, j + 1
            while depth:
                depth += css[k] == '{'; depth -= css[k] == '}'; k += 1
            out.append(f'{head}{{{_scope_css(css[j + 1:k - 1], S)}}}'); i = k; continue
        k = css.index('}', j)
        sels = []
        for sel in head.split(','):
            sel = sel.strip()
            if sel in (':root', 'html', 'body'): sels.append(S)
            elif sel == '*': sels.append(f'{S}, {S} *')
            else: sels.append(f'{S} {sel}')
        out.append(f'{", ".join(sels)}{{{css[j + 1:k]}}}'); i = k + 1
    return '\n'.join(out)

# library classes that share a name with white paper classes: neutralise the library's properties first
_SHARED = ['display', 'h1', 'h2', 'h3', 'label', 'meta', 'stat', 'quote', 'lead', 'body', 'small', 'photo', 'em', 'icon']
def RESET(S): return (', '.join(f'{S} .{c}' for c in _SHARED)
         + '{font-family:inherit;font-weight:inherit;line-height:inherit;letter-spacing:inherit;object-fit:fill}'
         f'{S} img{{display:inline;max-width:100%}}{S} svg{{display:inline;overflow:hidden}}')
def PLACE(S): return f'{S} .page{{margin:0;position:absolute;left:0;top:0}}'   # after the white paper rules (they set a screen margin)

def pages(src_name, id_prefix, title, uses):
    S = f'.ab .wpdoc.wp-{id_prefix}'          # each paper's stylesheet only reaches its own pages
    html = open(WP / src_name).read().replace('{{LOGO}}', LOGO)
    html = re.sub(r'\{\{icon:([a-z0-9-]+)\}\}', lambda m: ICONS_ALL.get(m.group(1), m.group(0)), html)
    sheets = re.findall(r'<link rel="stylesheet" href="(assets/[^"]+\.css)">', html) or ['assets/sonim-whitepaper.css']
    css = '\n'.join(open(WP / f).read() for f in sheets) + '\n'.join(re.findall(r'<style>(.*?)</style>', html, flags=re.S))
    style = f'<style>{RESET(S)}{_scope_css(css, S)}{PLACE(S)}</style>'
    def img(m):
        path = m.group(1); key = 'wp_' + re.sub(r'[^a-z0-9]+', '_', path.rsplit('/', 1)[-1].rsplit('.', 1)[0].lower())
        if key not in EXTRA_IMG:                           # downscaled for the library page (print PDF keeps the originals)
            from PIL import Image
            import io
            im = Image.open(WP / path)
            alpha = im.mode in ('RGBA', 'LA', 'P')
            im.thumbnail((500, 500) if alpha else (1400, 1400))   # cutouts are shown ~110 px tall; photos up to page width
            buf = io.BytesIO(); (im.convert('RGBA') if alpha else im.convert('RGB')).save(buf, 'PNG' if alpha else 'JPEG', **({} if alpha else {'quality': 85}))
            EXTRA_IMG[key] = f'data:image/{"png" if alpha else "jpeg"};base64,' + base64.b64encode(buf.getvalue()).decode()
        return f'data-img="{key}"'
    out = []
    for n, sec in enumerate(re.findall(r'<section class="page[^"]*"[^>]*>.*?</section>', html, flags=re.S)):
        sec = re.sub(r'src="(assets/img/[^"]+)"', img, sec)
        aid, name, use = uses[n] if n < len(uses) else (f'p{n + 1}', f'Page {n + 1}', 'Interior page')
        inner = f'{style if n == 0 else ""}<div class="wpdoc wp-{id_prefix} abs" data-name="Page" style="left:0;top:0;width:816px;height:1056px">{sec}</div>'
        out.append(('wp', artboard(f'{id_prefix}-{aid}', f'{title} · {name}', 816, 1056, WHITE, inner, use, 'doc')))
    return out, style

EMS, _style = pages('Sonim_EMS_Whitepaper.html', 'ems', 'EMS white paper', [
    ('opening', 'Opening page', 'Approved final V7 · hero photo, title, challenge and needs callout'),
    ('argument', 'The shift', 'Approved final V7 · comparison table, stats and use cases'),
    ('proof', 'Customer spotlight', 'Approved final V7 · two case studies and a quote band'),
    ('solution', 'Solution stack', 'Approved final V7 · devices, connectivity, accessories, management'),
    ('story', 'The real story', 'Approved final V7 · full-bleed closing photo')])
# the scoped stylesheet must be present wherever any EMS page renders on its own (e.g. Figma view of one set)
EMS = [(s, h.replace('<div class="wpdoc wp-ems abs"', _style + '<div class="wpdoc wp-ems abs"', 1) if i else h) for i, (s, h) in enumerate(EMS)]

RR, _style = pages('Sonim_Radio_Replacement_Whitepaper.html', 'rr', 'Radio replacement white paper', [
    ('opening', 'Introduction', 'Designer V1 · hero photo, title, the radio communication challenge'),
    ('shift', 'The shift', 'Designer V1 · comparison table, stats and use cases'),
    ('proof', 'Customer spotlight', 'Designer V1 layout · the two customer stories in the blog text, rugged band'),
    ('stack', 'Solution stack', 'Designer V1 · devices, networks, applications, accessories'),
    ('story', 'Why the Sonim XP Series?', 'Designer V1 · full-bleed closing photo')])
RR = [(s, h.replace('<div class="wpdoc wp-rr abs"', _style + '<div class="wpdoc wp-rr abs"', 1) if i else h) for i, (s, h) in enumerate(RR)]

RR2, _style = pages('Sonim_Radio_Replacement_Whitepaper_V2.html', 'rr2', 'Radio replacement white paper V2', [
    ('cover', 'Cover', 'US Letter · full blog text · V1 photo and title, the four key reasons'),
    ('interop', 'Introduction and interoperability', 'Interior · introduction, pull statement, LMR interoperability diagram'),
    ('cost', 'When the cost of LMR adds up', 'Interior · V1 photo, two customer stories with their numbers'),
    ('rugged', 'Ultra rugged · public safety networks', 'Interior · rugged text and device tile, three features, public safety panel'),
    ('apps', 'Application support', 'Interior · the seven PTT application partners'),
    ('accessories', 'Accessory support', 'Interior · four accessory partners with V1 product images'),
    ('closing', 'Why the Sonim XP Series?', 'V1 photo over a gray band with the XP Series devices')])
RR2 = [(s, h.replace('<div class="wpdoc wp-rr2 abs"', _style + '<div class="wpdoc wp-rr2 abs"', 1) if i else h) for i, (s, h) in enumerate(RR2)]

# Long-form case study (whitepaper/src/case-studies/*.html → scripts/paginate.js → Sonim_CaseStudy_*.html): page count varies
CS, _style = pages('Sonim_CaseStudy_Disney_Marathon.html', 'cs', 'Case study · Marathon (FLORIAN + XP Pro)', [
    ('opening', 'Opening page', 'US Letter · hero, co-brand with customer logo slot, title, at-a-glance sidebar, Challenge starts'),
    ('p2', 'Page 2', 'Challenge continues (pain-point cards) · Solution block'),
    ('p3', 'Page 3', 'Solution continues · Why Sonim block'),
    ('p4', 'Page 4', 'Results block: stats, outcome cards, customer quote'),
    ('p5', 'Closing page', 'Results end, About Sonim, closing photo')])
CS = [(s, h.replace('<div class="wpdoc wp-cs abs"', _style + '<div class="wpdoc wp-cs abs"', 1) if i else h) for i, (s, h) in enumerate(CS)]

# Inova + FirstNet white paper: the approved final V3 (reference/Inova and FirstNet Whitepaper V3), replaces the
# coded version (templates_healthcare.py) that preceded it
INOVA, _style = pages('Sonim_Inova_Whitepaper.html', 'inova', 'Inova white paper', [
    ('opening', 'Opening page', 'Approved final V3 · hero photo, title, introduction, pull quote, callout'),
    ('strategy', 'A shift in strategy', 'Approved final V3 · solution products, system in practice, three benefits'),
    ('application', 'Real world application', 'Approved final V3 · continuity of care, callout, photo with pull quote'),
    ('integration', 'From implementation to integration', 'Approved final V3 · hero photo, measurable impact in three columns'),
    ('conclusion', 'Conclusion', 'Approved final V3 · hero photo, product on a gray band, pull quote'),
    ('about', 'About us', 'Approved final V3 · about Sonim, partners, closing photo band')])
INOVA = [(s, h.replace('<div class="wpdoc wp-inova abs"', _style + '<div class="wpdoc wp-inova abs"', 1) if i else h) for i, (s, h) in enumerate(INOVA)]
