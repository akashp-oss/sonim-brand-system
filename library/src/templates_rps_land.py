"""Sonim Rugged Performance Standards · social series, V2 (Dec 2026): one 1200 x 627 landscape post per standard.

Client: the brief (Sonim_RPS_social_series.docx) is a series of individual posts, one per standard, so each standard
gets its own landscape post (V1 in the library, 4:5 portrait, stays as the earlier version).
On each graphic: the standard's name, a headline and ONE supporting line, all lifted from that post's copy (the full
copy and hashtags go in the caption). The brief has no Post 8; numbering follows the brief.
Photos: free Pexels photos, one per standard (Pexels licence, no attribution required), ids in PHOTOS.
One fixed grid on every post: photo on the right, text on the left in the same place, logo bottom-left.
"""
from gen import *

W, H, M, X = 1200, 627, 64, 12
PHOTO_L = 548                         # photo from here to the right edge
TEXT_W = PHOTO_L - M - 52             # text column width
PHOTOS = {  # library/src/img/rpsl_<key>.jpg  <-  pexels.com/photo/<id>
    'intro': 4956920, 'water': 28447806, 'temp': 926427, 'glove': 357538, 'dust': 34334647, 'drop': 28812508,
    'audio': 8973132, 'shock': 9331953, 'puncture': 5194861, 'chem': 13065696, 'pressure': 39988439}
F = []


def post(n, key, label, headline, line, pos='50% 50%', hsize=56):
    inner = (photo(f'Photo · {label}', f'rpsl_{key}', PHOTO_L, 0, W - PHOTO_L, H, pos)
             + page_notch(X, 72)
             + stack('Text', [
                   text('Label', label, 'label', RED, 22),
                   text('Headline', headline, 'h1', BLACK, hsize, {'line-height': f'{hsize + 4}px', 'margin-top': '6px'}),
                   text('Supporting line', line, 'body', BLACK, 22, {'line-height': '30px', 'margin-top': '18px'})],
                   l=M, t=72, w=TEXT_W, gap=0)
             + logo(112, BLACK, l=M, b=44)
             + text('Series', 'Rugged Performance Standards', 'meta abs', '#515151', 14,
                    {'left': px(M + 112 + 24), 'bottom': '50px', 'line-height': '16px'}))
    F.append(('rps-land', artboard(f'rpsl-{n:02d}', f'RPS · {n:02d} {label}', W, H, WHITE, inner,
                                   f'Post {n} · landscape', 'land')))


# Copy: the brief's own phrases (cut, never rewritten) in the voice of the approved posts
# ("Built for the job.", "Heard over the noise.", "Large, tactile keys", "100 dB+ dual front speakers").
# The brief's sample images were references only. No "Sonim is…" openers.
post(1, 'intro', 'Rugged Performance Standards',
     'Your device can’t be\n**the weak link.**',
     '12 benchmarks for durability and endurance, shaped by more than a decade of real-world feedback.', '50% 45%')
post(2, 'water', 'Waterproof',
     'Severe weather\nmoves in.\n**The mission\ndoesn’t stop.**',
     'IPX8: freshwater submersion up to 6.5 feet for 30 minutes.', '45% 55%', hsize=48)
post(3, 'temp', 'Extreme temperatures',
     'Freezing cold.\nIntense heat.\n**Ready for\nthe extremes.**',
     'Fully operational from -4°F to 131°F, with a 4900mAh Li-Ion quick-charge battery.', '45% 50%', hsize=48)
post(4, 'glove', 'Glove-friendly display',
     'Gloves on.\n**Work on.**',
     'Large, glove-friendly physical keys, so teams don’t stop to remove their protective gear.', '55% 50%')
post(5, 'dust', 'Dust protection',
     'Keep the\n**dust out.**',
     'IP6X-rated protection. Completely dust-tight.', '60% 50%')
post(6, 'drop', 'Drop resistant',
     'Built to\n**take the fall.**',
     'Drop-resistant up to 2 meters (6.5 feet) onto concrete.', '50% 30%')
post(7, 'audio', 'Extra-loud audio',
     'Loud site.\n**Louder audio.**',
     '100 dB+ speaker performance with noise cancellation for loud, clear audio.', '30% 50%')
post(9, 'shock', 'Shocks and vibration',
     'Stays strong\n**when the job\ngets rough.**',
     'Withstands sudden shocks up to 30G and vibration from 5Hz to 500Hz.', '50% 50%', hsize=48)
post(10, 'puncture', 'Puncture resistant',
     'Protection\n**where it counts.**',
     'A Gorilla Glass lens and hardened rubber housing withstand impacts up to 4J.', '50% 50%')
post(11, 'chem', 'Oil and chemical resistant',
     'Made for\n**the realities\nof the job.**',
     'Resists petroleum oils and cleaning solvents.', '60% 50%', hsize=48)
post(12, 'pressure', 'Pressure resistant',
     'Built to take\nthe pressure.\n**Literally.**',
     'Engineered to withstand loads up to one metric ton.', '55% 60%', hsize=48)
