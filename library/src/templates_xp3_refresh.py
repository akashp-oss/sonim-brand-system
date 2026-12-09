"""XP3plus 5G · device refresh series (Dec 2026): three LinkedIn / Facebook landscape posts, 1200 x 627.

Brief (client, Dec 2026): promote the XP3plus 5G to organizations replacing aging rugged flip phones or moving from LTE
to 5G. Positioned with Verizon's market in mind, but no Verizon name or branding on the graphics.
Copy: client doc "XP3plus 5G Social Copy - Verizon Competitor Positioning". The full post copy and hashtags go in the
caption; the graphic carries a headline lifted from the copy and its three strongest points (post 2: Keep / Gain).
Look: the client's XP3plus 5G finals (reference/figma-final/xp3/): product on black, red 5G, worker photography.
Images: the XP3plus 5G photos and renders from those finals (library/src/img/fg_*).
"""
from gen import *

W, H, M, X = 1200, 627, 64, 12
F = []


def callout(key, title, color, tile=WHITE):
    """Icon in a small tile + one-line title (the post's three strongest points)."""
    t = box('Icon tile', w=52, h=52, style={'background': tile, 'display': 'flex', 'align-items': 'center',
                                            'justify-content': 'center', 'flex': 'none'}, inner=icon(key, 40, title))
    return box(title, cls='row', style={'gap': '16px', 'align-items': 'center'},
               inner=t + text('Title', title, 'h3', color, 20, {'line-height': '24px'}))


def bar_item(content, color):
    return box(content, cls='row', style={'gap': '12px', 'align-items': 'center'},
               inner=box('Bar', w=4, h=18, style={'background': RED, 'flex': 'none'}) + text('Item', content, 'body', color, 18, {'line-height': '24px'}))


# ---------------------------------------------------------------- 1 · Refreshing devices (light, worker photo)
p1 = (photo('Worker with XP3plus 5G', 'fg_3965_639', 640, 0, 560, H, '30% 50%')
      + page_notch(X, 64)
      + stack('Headline block', [
            text('Label', 'XP3plus 5G', 'label', RED, 20),
            text('Headline', 'Familiar to workers.\n**Ready for what’s next.**', 'h1', BLACK, 44, {'line-height': '48px', 'margin-top': '4px'}),
            text('Lead', 'When your workforce is ready to upgrade, the XP3plus 5G makes the transition simple.', 'lead', BLACK, 20,
                 {'line-height': '26px', 'margin-top': '10px', 'max-width': '480px'})], l=M, t=64, w=540, gap=8)
      + stack('Callouts', [callout('ptt', 'Oversized Push-to-Talk button', BLACK),
                           callout('sos', 'Dedicated Emergency key', BLACK),
                           callout('battery', '3000mAh removable battery', BLACK)], l=M, t=316, w=540, gap=14)
      + logo(120, BLACK, l=M, b=44))
F.append(('xp3', artboard('xp3-refresh-flip', 'XP3plus 5G · Refresh the rugged flip', W, H, GRAY, p1,
                          'Post 1 · replacing aging rugged flip phones', 'land')))

# ---------------------------------------------------------------- 2 · LTE to 5G (product on black, red 5G)
def keep_gain(title, items, color):
    return stack(title, [text('Column title', title, 'h3', color, 20, {'line-height': '24px'})]
                 + [bar_item(i, WHITE) for i in items], gap=10)

p2 = (text('5G graphic', '5G', 'display', RED, 360, {'--bleed': '1', 'position': 'absolute', 'left': '640px', 'top': '96px',
                                                     'line-height': '360px', 'letter-spacing': '-0.04em'})
      + cutout('XP3plus 5G', 'fg_3862_11226', 776, 44, 270, 540)
      + page_notch(X, 64)
      + stack('Headline block', [
            text('Label', 'XP3plus 5G · From LTE to 5G', 'label', RED, 20),
            text('Headline', 'Keep what teams know.\n**Gain 5G.**', 'h1', WHITE, 44, {'line-height': '48px', 'margin-top': '4px'})],
            l=M, t=64, w=560, gap=8)
      + box('Keep and gain', l=M, t=262, w=560, cls='row', style={'gap': '40px', 'align-items': 'flex-start'},
            inner=keep_gain('What teams keep', ['Physical keypad', 'Dedicated PTT button', 'Rugged durability'], WHITE)
                  + keep_gain('What teams gain', ['5G connectivity', 'Faster performance', 'Long-term network readiness'], RED))
      + logo(120, WHITE, l=M, b=44))
F.append(('xp3', artboard('xp3-refresh-5g', 'XP3plus 5G · Keep what works, gain 5G', W, H, BLACK, p2,
                          'Post 2 · upgrading from LTE to 5G', 'land')))

# ---------------------------------------------------------------- 3 · Ruggedness (black, worker photo)
p3 = (photo('XP3plus 5G on a tool belt', 'fg_3955_335', 700, 0, 500, H, '50% 45%')
      + page_notch(X, 64)
      + stack('Headline block', [
            text('Label', 'XP3plus 5G', 'label', RED, 20),
            text('Headline', 'Durability isn’t\n**up for debate.**', 'h1', WHITE, 44, {'line-height': '48px', 'margin-top': '4px'}),
            text('Lead', 'Engineered for the demanding conditions frontline teams face every day.', 'lead', WHITE, 20,
                 {'line-height': '26px', 'margin-top': '10px', 'max-width': '470px'})], l=M, t=64, w=580, gap=8)
      + stack('Callouts', [callout('rps-general', 'MIL-STD-810H · IP68 · IPX9K', WHITE),
                           callout('flame', 'Non-Incendive Class I, II, III Div 2', WHITE),
                           callout('battery', '3000mAh removable battery', WHITE)], l=M, t=316, w=600, gap=14)
      + logo(120, WHITE, l=M, b=44))
F.append(('xp3', artboard('xp3-refresh-rugged', 'XP3plus 5G · Durability isn’t up for debate', W, H, BLACK, p3,
                          'Post 3 · rugged durability and reliability', 'land')))
