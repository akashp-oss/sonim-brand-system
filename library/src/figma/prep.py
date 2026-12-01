"""One-off: turn the Figma exports (scratch) into library assets.
Images -> ../img/fg_<node>.png|jpg cropped to the poster; vectors -> svg/<key>.svg cleaned; positions -> assets.json."""
import json, re, sys
from pathlib import Path
from PIL import Image
SCR = Path(sys.argv[1])            # scratchpad/ed
HERE = Path(__file__).parent; IMG = HERE.parent / 'img'; SVG = HERE / 'svg'; SVG.mkdir(exist_ok=True)
REG = {'rr-car-1': (412, 4656, 1080, 1350), 'rr-car-2': (1556, 4656, 1080, 1350), 'rr-car-3': (2700, 4656, 1080, 1350),
       'rr-car-4': (3848, 4656, 1080, 1350), 'rr-car-5': (4984, 4656, 1080, 1350), 'rr-car-6': (6132, 4656, 1080, 1350),
       'rr-list': (1568, 6180, 1080, 1350), 'rr-tagline': (2700, 6180, 1080, 1350), 'rr-stat': (405, 6175, 1080, 1350),
       'rr-mf-1': (412, 7604, 1080, 1350), 'rr-mf-2': (1568, 7604, 1080, 1350), 'rr-mf-3': (2724, 7604, 1080, 1350),
       'rr-mf-4': (3880, 7604, 1080, 1350), 'rr-mf-5': (5036, 7604, 1080, 1350),
       'xp3-flip-dark-closed': (204, 240, 986, 660), 'xp3-flip-dark-open': (1232, 240, 986, 660), 'xp5s-count-on': (3820, 240, 988, 660),
       'xp3-og-photo': (2584, 266, 986, 660), 'xp3-flip-light-closed': (204, 968, 986, 660), 'xp3-flip-light-open': (1232, 968, 986, 660),
       'xp3-og-1': (2584, 988, 986, 660), 'xp5s-powerful': (3820, 1016, 988, 660), 'xp3-hand-light': (204, 1728, 1080, 1080),
       'xp3-hand-dark': (1344, 1728, 1080, 1080), 'xp3-og-3': (2584, 1728, 986, 660), 'xp3-enterprise': (12424, 1952, 660, 988),
       'xp3-og-4': (2584, 2476, 986, 660), 'xp3-job': (12424, 3020, 660, 986), 'xp3-og-2': (2584, 3200, 986, 660),
       'xp3-sq-1': (9972, 4864, 1080, 1080), 'xp3-sq-2': (11172, 4864, 1080, 1080), 'xp3-hand-logo': (12480, 4864, 1080, 1080),
       'xp3-sq-3': (11172, 6024, 1080, 1080), 'xp3-story': (12480, 6024, 1080, 1920)}
RB = {'5184:1220': [413, 4657, 1080, 569], '5184:1243': [1555, 4657, 1080, 569], '5184:1250': [2700, 4657, 1080, 569], '5181:765': [4985, 4657, 1080, 1350],
      '5182:823': [6531, 5021, 549, 847], '5190:1879': [2996, 6616, 696, 840], '5189:1680': [892, 6569, 507, 783], '5184:1460': [1569, 7605, 1080, 1350],
      '5184:1494': [2725, 7605, 1080, 1350], '5184:1526': [3881, 7605, 1080, 1350], '5184:1153': [5431, 7976, 583, 830], '3862:11198': [291, 378, 204, 413],
      '3862:11240': [1278, 287, 285, 570], '4189:275': [3982, 409, 195, 390], '4189:276': [3863, 316, 225, 450], '3965:639': [2584, 235, 1215, 1255],
      '3862:11212': [291, 1103, 204, 413], '3862:11226': [1278, 1004, 285, 570], '4013:281': [2807, 987, 763, 660], '4013:278': [3159, 1048, 274, 548],
      '4198:261': [4528, 1084, 250, 500], '4193:358': [4392, 1206, 170, 339], '3862:11309': [204, 1730, 1074, 495], '3863:11336': [1344, 1730, 1074, 495],
      '4013:316': [2924, 1729, 646, 660], '4013:319': [2977, 1729, 344, 317], '3957:395': [2584, 2477, 986, 660], '3957:386': [12426, 1954, 659, 986],
      '3955:335': [12426, 3019, 660, 986], '3973:8173': [2788, 3200, 782, 660], '3973:8176': [2995, 3220, 575, 609], '3855:222': [10042, 5020, 378, 765],
      '3855:220': [11246, 5029, 391, 792], '3855:268': [12480, 4868, 1080, 1080], '3855:297': [11246, 6269, 316, 640], '3855:321': [12602, 6124, 636, 1288]}
layers = {**json.load(open(HERE / 'layers_radio.json')), **json.load(open(HERE / 'layers_xp.json'))}
assets = {}
for aid, units in layers.items():
    rx, ry, W, H = REG[aid]
    for u in units:
        if u['k'] != 'I': continue
        x, y, w, h = RB[u['id']]; x -= rx; y -= ry
        im = Image.open(SCR / 'img' / (u['id'].replace(':', '_') + '.png')).convert('RGBA')
        if im.size != (w, h): im = im.resize((w, h), Image.LANCZOS)
        l, t, r, b = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        im = im.crop((l - x, t - y, r - x, b - y))
        key = 'fg_' + u['id'].replace(':', '_')
        opaque = im.getchannel('A').getextrema()[0] == 255
        if opaque: im.convert('RGB').save(IMG / f'{key}.jpg', quality=84, optimize=True)
        else: im.save(IMG / f'{key}.png', optimize=True)
        assets[u['id']] = [key, l, t, r - l, b - t]
for f in (SCR / 'svg').glob('*.svg'):
    s = f.read_text()
    s = re.sub(r'<rect width="[\d.]+" height="[\d.]+" fill="#ADADAD"/>\n?', '', s)
    s = re.sub(r'<rect width="14101" height="9104"[^>]*/>\n?', '', s)
    (SVG / f.name).write_text(s)
json.dump(assets, open(HERE / 'assets.json', 'w'), indent=0)
print(len(assets), 'images')
