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

def pages(src_name, id_prefix, title, uses, w=816, h=1056, client=False):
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
        inner = f'{style if n == 0 else ""}<div class="wpdoc wp-{id_prefix} abs" data-name="Page" style="left:0;top:0;width:{w}px;height:{h}px">{sec}</div>'
        out.append(('wp', artboard(f'{id_prefix}-{aid}', f'{title} · {name}', w, h, WHITE, inner, use, 'doc', client)))
    return out, style

EMS, _style = pages('Sonim_EMS_Whitepaper.html', 'ems', 'EMS white paper', [
    ('opening', 'Cover', 'Approved V7'),
    ('argument', 'The shift', 'Approved V7'),
    ('proof', 'Customers', 'Approved V7'),
    ('solution', 'Solution stack', 'Approved V7'),
    ('story', 'Closing', 'Approved V7')])
# the scoped stylesheet must be present wherever any EMS page renders on its own (e.g. Figma view of one set)
EMS = [(s, h.replace('<div class="wpdoc wp-ems abs"', _style + '<div class="wpdoc wp-ems abs"', 1) if i else h) for i, (s, h) in enumerate(EMS)]

RR, _style = pages('Sonim_Radio_Replacement_Whitepaper.html', 'rr', 'Radio white paper V1', [
    ('opening', 'Cover', 'Designer V1'),
    ('shift', 'The shift', 'Designer V1'),
    ('proof', 'Customers', 'Designer V1'),
    ('stack', 'Solution stack', 'Designer V1'),
    ('story', 'Closing', 'Designer V1')])
RR = [(s, h.replace('<div class="wpdoc wp-rr abs"', _style + '<div class="wpdoc wp-rr abs"', 1) if i else h) for i, (s, h) in enumerate(RR)]

RR2, _style = pages('Sonim_Radio_Replacement_Whitepaper_V2.html', 'rr2', 'Radio white paper V2', [
    ('cover', 'Cover', 'Approved V2'),
    ('interop', 'Interoperability', 'Approved V2'),
    ('cost', 'Cost of LMR', 'Approved V2'),
    ('rugged', 'Ultra rugged', 'Approved V2'),
    ('apps', 'Applications', 'Approved V2'),
    ('accessories', 'Accessories', 'Approved V2'),
    ('closing', 'Closing', 'Approved V2')])
RR2 = [(s, h.replace('<div class="wpdoc wp-rr2 abs"', _style + '<div class="wpdoc wp-rr2 abs"', 1) if i else h) for i, (s, h) in enumerate(RR2)]

# Long-form case study (whitepaper/src/case-studies/*.html → scripts/paginate.js → Sonim_CaseStudy_*.html): page count varies
RR3, _style = pages('Sonim_Radio_Replacement_Whitepaper_V3.html', 'rr3', 'Radio white paper V3', [
    ('cover', 'Cover', 'Client V3 layout, rebuilt'), ('interop', 'Interoperability', 'Client V3 layout, rebuilt'),
    ('cost', 'Cost', 'Client V3 layout, rebuilt'), ('rugged', 'Ultra-rugged', 'Client V3 layout, rebuilt'),
    ('ecosystem', 'Ecosystem', 'Client V3 layout, rebuilt'), ('closing', 'Closing', 'Client V3 layout, rebuilt')])
RR3 = [(s, h.replace('<div class="wpdoc wp-rr3 abs"', _style + '<div class="wpdoc wp-rr3 abs"', 1) if i else h) for i, (s, h) in enumerate(RR3)]

CS, _style = pages('Sonim_CaseStudy_Disney_Marathon.html', 'cs', 'Case study · Marathon', [
    ('opening', 'Cover', 'Long-form case study'),
    ('p2', 'Page 2', 'Long-form case study'),
    ('p3', 'Page 3', 'Long-form case study'),
    ('p4', 'Page 4', 'Long-form case study'),
    ('p5', 'Closing', 'Long-form case study')])
CS = [(s, h.replace('<div class="wpdoc wp-cs abs"', _style + '<div class="wpdoc wp-cs abs"', 1) if i else h) for i, (s, h) in enumerate(CS)]

# Inova + FirstNet white paper: the approved final V3 (reference/Inova and FirstNet Whitepaper V3), replaces the
# coded version (templates_healthcare.py) that preceded it
INOVA, _style = pages('Sonim_Inova_Whitepaper.html', 'inova', 'Inova white paper', [
    ('opening', 'Cover', 'Approved V3'),
    ('strategy', 'Strategy', 'Approved V3'),
    ('application', 'Application', 'Approved V3'),
    ('integration', 'Integration', 'Approved V3'),
    ('conclusion', 'Conclusion', 'Approved V3'),
    ('about', 'About us', 'Approved V3')])
INOVA = [(s, h.replace('<div class="wpdoc wp-inova abs"', _style + '<div class="wpdoc wp-inova abs"', 1) if i else h) for i, (s, h) in enumerate(INOVA)]

# Corporate sustainability report 2026: the client's final V2.2 (reference/CSR Report 2026 V2.2), imported page for
# page with pdf2html.py + fit_text.js. Landscape, 1088 x 612 (1 PDF unit = 1 px). The red hand-drawn underlines and
# circles on key figures are part of the design (vectors), not review marks.
_CSR_PAGES = ['Cover', 'Contents', 'Executive summary', '1 · About this report', 'Report profile', 'GRI statement of use',
    '2 · Strategy and policy', 'Mission', 'Policy commitments', '3 · About Sonim and governance', '4 · Stakeholders',
    'Material topics', '5 · Environmental responsibility', 'Environmental management', 'Energy, water and emissions',
    'Climate targets', 'Environmental objectives', 'Materials and packaging', '6 · End-of-life and take-back',
    '7 · Human rights', 'Raising concerns', '8 · Labor practices', 'Training and development', 'Diversity',
    'Health and safety', '9 · Society', 'Business ethics', 'Responsible supply chain', 'Communities',
    '10 · Product responsibility', '11 · Public access', 'Appendix A · GRI index', 'GRI index, continued']
CSR, _style = pages('Sonim_CSR_Report_2026.html', 'csr', 'CSR report 2026',
    [(f'p{i + 1:02d}', n, 'Client final V2.2') for i, n in enumerate(_CSR_PAGES)], w=1088, h=612, client=True)
CSR = [(s, h.replace('<div class="wpdoc wp-csr abs"', _style + '<div class="wpdoc wp-csr abs"', 1) if i else h) for i, (s, h) in enumerate(CSR)]


# ---------------------------------------------------------------- versioned document sets
# Each white paper / case study is one set in the library: a cover card with a version dropdown that expands to all
# its pages. Newest version first; the newest is shown by default. Add a version: build its pages above, list it here.
def _versioned(set_id, title, versions):
    out = []
    for label, note, pages_ in versions:
        for i, (sec, h) in enumerate(pages_):
            h = h.replace('<figure class="frame"', f'<figure class="frame" data-set="{set_id}" data-set-title="{title}" '
                          f'data-ver="{label}" data-ver-note="{note}" data-page="{i + 1}"', 1)
            out.append((sec, h))
    return out
DOCSETS = [
    ('radio', 'Radio replacement white paper', [('V3', 'client layout, rebuilt', RR3), ('V2', 'full blog text', RR2), ('V1', 'designer', RR)]),
    ('ems', 'EMS white paper', [('V7', 'approved final', EMS)]),
    ('inova', 'Inova white paper', [('V3', 'approved final', INOVA)]),
    ('marathon', 'Case study · Marathon', [('V1', 'long-form case study', CS)]),
    ('csr', 'Corporate sustainability report 2026', [('V2.2', 'client final', CSR)]),
]
VERSIONED = {sid: _versioned(sid, t, v) for sid, t, v in DOCSETS}
