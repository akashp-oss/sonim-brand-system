from gen import *

# "Reddit said it. Not us." (XP5plus 5G user reviews). In the Figma file this post is a single flattened bitmap
# (node 3859:11164, 997 x 561), so it is rebuilt here by hand as editable layers: live text, cards as auto layout
# stacks, vector stars and notch. Same layout, copy and colours as the Figma image (reference/figma-final/xp5s/).
W, H, SPLIT = 997, 561, 488
INK, STAR = '#2B2B2B', '#F7D917'
def stars(n=5, size=17, big=2):
    pts = '12,1 15,9 23.5,9 16.5,14 19,22.5 12,17.5 5,22.5 7.5,14 0.5,9 9,9'
    one = lambda s: f'<svg data-name="Star" width="{s}" height="{s}" viewBox="0 0 24 24" style="flex:none"><polygon points="{pts}" fill="{STAR}"/></svg>'
    return box('Stars', cls='stack', style={'flex-direction': 'row', 'gap': '7px', 'align-items': 'center'},
               inner=''.join(one(size + (4 if i == big else 0)) for i in range(n)))
def card(name, l, t, w, h, items, align='flex-start', pad='22px 24px', justify='center'):
    return box(name, l=l, t=t, w=w, h=h, cls='stack', inner=''.join(items),
               style={'background': WHITE, 'border-radius': '10px', 'padding': pad, 'box-sizing': 'border-box', 'gap': '10px',
                      'align-items': align, 'justify-content': justify, 'text-align': 'center' if align == 'center' else 'left'})
def quote_mark(l, t, close=False):
    return text('Quote mark', '”' if close else '“', 'abs', INK, 92, {'left': px(l), 'top': px(t), 'font-weight': '700', 'line-height': '1', '--bleed': '1'})
def body(name, s, size=17, w=None):
    return text(name, s, '', INK, size, {'font-weight': '700', 'line-height': '1.2', 'width': px(w) if w else None})
def small(name, s, w=None):
    return text(name, s, '', INK, 12, {'line-height': '1.3', 'width': px(w) if w else None})

notch = f'<svg data-name="Notch" class="abs" width="12" height="150" viewBox="0 0 12 150" style="left:{SPLIT}px;top:130px"><path d="M0 0L12 8V142L0 150Z" fill="{BLACK}"/></svg>'
inner = (fill('Review panel', GRAY, l=SPLIT, t=0, w=W - SPLIT, h=H) + fill('Black panel', BLACK, l=0, t=0, w=SPLIT, h=H) + notch
         + logo(122, WHITE, l=58, t=55)
         + stack('Headline block', [text('Headline', 'Reddit\nsaid it.\nNot us.', 'h1', RED, 84, {'font-weight': '700', 'line-height': '0.9', 'letter-spacing': '-0.01em'}),
                                    text('Subhead', 'Real experience from Sonim XP5plus series users', '', WHITE, 17, {'line-height': '1.3'})], l=58, t=133, w=400, gap=22)
         + card('Review 1', 545, 80, 210, 127, [body('Quote', 'Solid, reliable,\nand surprisingly\nlightweight.')], pad='26px 24px 22px 34px')
         + card('Review 2', 777, 80, 180, 127, [body('Quote', 'Sonim does\nit again.'), stars()], align='center')
         + card('Review 3', 549, 236, 210, 165, [body('Quote', 'If you want a phone\nthat’s indestructible,\nhas great battery life,\nmodern Android\nspecs, and a brick\nbar form factor, then\nthis is your phone.', 16)], pad='12px 12px 10px 30px')
         + card('Review 4', 779, 236, 172, 165, [stars(), body('Quote', 'I’m loving my\nSonim XP5plus.'), small('Note', 'Rugged, dependable, and\nbuilt for everyday use.')], align='center', pad='12px 12px 30px', justify='flex-start')
         + card('Review 5', 547, 425, 410, 86, [body('Quote', 'Google Voice Assist! It works flawlessly.'), small('Note', 'Voice-to-text and hands-free operation work exactly as expected.')], align='center', pad='14px 16px')
         + f'<svg data-name="Bubble tail" class="abs" width="22" height="14" viewBox="0 0 22 14" style="left:738px;top:510px"><path d="M0 0H22L4 14Z" fill="{WHITE}"/></svg>'
         + quote_mark(557, 52) + quote_mark(560, 208) + quote_mark(893, 374, close=True))
ARTBOARD = artboard('xp5s-reddit', 'Reddit said it · user reviews', W, H, BLACK, inner,
                    'Figma final is a flat image: rebuilt here as editable layers', 'land', client=True)
