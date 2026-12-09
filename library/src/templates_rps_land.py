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


def post(n, key, label, headline, line, pos='50% 50%', hsize=48):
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


post(1, 'intro', 'Rugged Performance Standards',
     'Your device can’t be\n**the weak link.**',
     '12 benchmarks for durability and endurance, shaped by more than a decade of real-world feedback.', '50% 45%')
post(2, 'water', 'Waterproof',
     'When severe weather moves in, **the mission doesn’t stop.**',
     'With IPX8 protection, Sonim devices can withstand freshwater submersion up to 6.5 feet for 30 minutes.', '45% 55%')
post(3, 'temp', 'Extreme temperatures',
     'Sonim is built\n**for the extremes.**',
     'Fully operational from -4°F to 131°F, with a 4900mAh Li-Ion quick-charge battery supporting long days on the job.', '45% 50%')
post(4, 'glove', 'Glove-friendly display',
     'When the job requires gloves, **communication still needs to be quick and simple.**',
     'Large, glove-friendly physical keys make the device easier to operate while wearing heavy work gloves.', '55% 50%', hsize=38)
post(5, 'dust', 'Dust protection',
     'Sonim is built to\n**keep the dust out.**',
     'With IP6X-rated protection, Sonim devices are completely dust-tight.', '60% 50%')
post(6, 'drop', 'Drop resistant',
     'Sonim is built to\n**take the fall.**',
     'Impact-resistant construction designed to withstand drops of up to 2 meters (6.5 feet) onto concrete.', '50% 30%')
post(7, 'audio', 'Extra-loud audio',
     'Sonim is built to\n**cut through the noise.**',
     '100dB+ speaker performance and noise cancellation, designed to deliver loud, clear audio in demanding environments.', '30% 50%')
post(9, 'shock', 'Shocks and vibration',
     'Engineered to stay strong **when the job gets rough.**',
     'Designed to withstand sudden shocks of up to 30G and vibrations ranging from 5Hz to 500Hz.', '50% 50%')
post(10, 'puncture', 'Puncture resistant',
     'Sonim is built with\n**protection where it counts.**',
     'A durable Gorilla Glass lens and hardened rubber housing are engineered to withstand impacts of up to 4J of energy.', '50% 50%')
post(11, 'chem', 'Oil and chemical resistant',
     'Sonim is built for\n**the realities of the job.**',
     'Designed to resist petroleum oils and cleaning solvents.', '60% 50%')
post(12, 'pressure', 'Pressure resistant',
     'Sonim is built to\n**take the pressure. Literally.**',
     'Engineered to withstand loads of up to one metric ton.', '55% 60%')
