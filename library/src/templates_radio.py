from gen import *
from templates_social import counter, swipe, item

# Radio replacement blog · LinkedIn set (client brief 2026-11-24). Every artwork is 1080 x 1350 (4:5 portrait,
# LinkedIn feed and document-carousel size). Copy is the client's, verbatim; headings in sentence case (brand rule).
# No URL on artwork (the post text carries the link). Carrier names as text, no third-party logos.
# Devices: XP5plus (radio-style PTT) and XP Pro (img/xppro_ptt.png = brand/make_xppro_ptt.py: the client's render
# with a generic PTT screen). Product renders on Sonim Gray (brand rule). Photography only where it fits the story.
F = []
SECTION_META_EXTRA = [('radio', 'Radio replacement · LinkedIn',
                       'Radio replacement blog, LinkedIn 4:5 (1080 × 1350): a 6-slide carousel, a stat card, '
                       'a listicle, a tagline card and a 5-slide myth vs. fact carousel. Carousel, listicle, tagline and myth vs. fact are the client\'s Figma finals. Upload the carousel as a PDF document post.')]
X, M, W, H = 16, 80, 1080, 1350

def post(aid, name, bg, inner, use):
    F.append(('radio', artboard(aid, name, W, H, bg, inner, use, 'post')))

def devices(l, t, h, name='Devices'):
    """XP5plus in front of the XP Pro, bottoms aligned. h = height of the taller device."""
    pw, ph = round(h * 450 / 870), h
    xw, xh = round(h * 0.86 * 620 / 1171), round(h * 0.86)
    return box(name, l=l, t=t, w=pw + xw - 40, h=h, cls='group', inner=
               cutout('XP Pro', 'xppro_ptt', 0, 0, pw, ph) + cutout('XP5plus 5G', 'xp5', pw - 40, h - xh, xw, xh))

# ================================================================ 2 · STAT CARD "$2,600 per device"
c = (page_notch(X, 120)
     + stack('Stat block', [text('Label', 'Per device', 'label', RED, 30),
                            text('Stat', '$2,600', 'stat', RED, 230, {'margin-top': '6px'}),
                            text('Subhead', 'Saved per device by switching from rented radios to **rugged push-to-talk phones.**', 'h2', BLACK, 52, {'margin-top': '12px'})],
             l=M, t=120, w=920, gap=10)
     + devices(560, 640, 520)
     + text('Footnote', 'Based on a customer’s own cost analysis.', 'small abs', BLACK, 22, {'left': px(M), 'top': '1100px', 'width': '420px'})
     + logo(170, BLACK, l=M, b=M))
post('rr-stat', 'Radio · Stat card $2,600', GRAY, c, 'Stat card · devices on Sonim Gray, footnote as sourced in the brief')


# ================================================================ FIGMA FINALS (client-edited, 2026-12-01)
# The client finished the carousel, listicle, tagline card and myth vs. fact carousel in Figma
# (NEXA file, section "Social media", node 3854:3). Those are the approved versions: shown here exactly as
# exported, full-size crops of the section render (loose layers included). Masters: reference/figma-final/radio-linkedin/.
# They replace the coded drafts of those pieces. Note: the Figma file sets them in Inter Bold, not Akzidenz.
FIGMA = [('rr-car-1', 'Radio carousel · 1 Cover'), ('rr-car-2', 'Radio carousel · 2 The quote'), ('rr-car-3', 'Radio carousel · 3 The switch'),
         ('rr-car-4', 'Radio carousel · 4 What they gained'), ('rr-car-5', 'Radio carousel · 5 The result'), ('rr-car-6', 'Radio carousel · 6 End slide'),
         ('rr-list', 'Radio · 5 things to know'), ('rr-tagline', 'Radio · Radio simplicity, one rugged device'),
         ('rr-mf-1', 'Radio myth vs. fact · 1 Cover'), ('rr-mf-2', 'Radio myth vs. fact · 2 Myth 1'), ('rr-mf-3', 'Radio myth vs. fact · 3 Myth 2'),
         ('rr-mf-4', 'Radio myth vs. fact · 4 Myth 3'), ('rr-mf-5', 'Radio myth vs. fact · 5 End slide')]
stat = F[:]
F = [('radio', artboard(aid, name, W, H, WHITE, photo('Figma final', 'figma_' + aid.replace('-', '_'), 0, 0, W, H),
                        'Final from Figma (client-edited) · exact export, reference master in reference/figma-final', 'post'))
     for aid, name in FIGMA[:8]] + stat + [
    ('radio', artboard(aid, name, W, H, WHITE, photo('Figma final', 'figma_' + aid.replace('-', '_'), 0, 0, W, H),
                       'Final from Figma (client-edited) · exact export, reference master in reference/figma-final', 'post'))
    for aid, name in FIGMA[8:]]
