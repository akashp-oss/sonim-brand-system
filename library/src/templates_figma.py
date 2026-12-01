from gen import *

# Client-made social posts, finished in Figma (NEXA file, page "Sonim assets", section "Social media", 3854:3), 2026-12-01.
# Shown exactly as designed: each is a full-size render of the Figma section (loose layers included), saved as the
# reference master in reference/figma-final/<section>/ and embedded here as an image artboard. Variants of the same
# post (dark/light, flip open/closed) sit next to each other. Raw source photos on that canvas are not posts and are left out.
F = []
SECTION_META_EXTRA = [
    ('xp3', 'XP3plus 5G · Verizon launch', 'Client finals from Figma: landscape posts, "OG flip" series, squares, portraits and a story. Variants sit side by side.'),
    ('xp5s', 'XP5plus 5G · social', 'Client finals from Figma: Verizon posts, the Reddit user-review post and the homepage banner.'),
    ('xppt', 'XP Pro Thermal · launch', 'Client final from Figma: launch banner.'),
    ('moments', 'Moments', 'Client finals from Figma: remembrance and appreciation posts.'),
]
POSTS = [
    ('xp3', 'xp3-flip-dark-closed', 'Go-anywhere flip · dark, closed', 986, 660),
    ('xp3', 'xp3-flip-dark-open', 'Go-anywhere flip · dark, open', 986, 660),
    ('xp3', 'xp3-flip-light-closed', 'Go-anywhere flip · light, closed', 986, 660),
    ('xp3', 'xp3-flip-light-open', 'Go-anywhere flip · light, open', 986, 660),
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
    ('xp3', 'xp3-enterprise', 'Built for enterprise · portrait', 657, 986),
    ('xp3', 'xp3-job', 'Built for the job · portrait', 660, 986),
    ('xp3', 'xp3-story', 'XP3 Plus 5G · story', 1080, 1920),
    ('xp5s', 'xp5s-count-on', 'Count on staying connected', 986, 660),
    ('xp5s', 'xp5s-powerful', 'Powerful connectivity just got an upgrade', 986, 660),
    ('xp5s', 'xp5s-reddit', 'Reddit said it · user reviews', 997, 561),
    ('xp5s', 'xp5s-web', 'Powerful connectivity · homepage banner (screenshot)', 1897, 817),
    ('xppt', 'xppt-banner', 'The all-new XP Pro Thermal 5G smartphone', 1200, 563),
    ('moments', 'mo-911', 'We serve those who serve us · 9/11', 1080, 1076),
    ('moments', 'mo-firefighter', 'Firefighter Appreciation Month', 989, 660),
]
def fmt(w, h):
    return 'story' if h > w * 1.6 else 'post' if abs(w - h) < 40 or h > w else 'land'
for sec, aid, name, w, h in POSTS:
    F.append((sec, artboard(aid, name, w, h, WHITE, photo('Figma final', 'figma_' + aid.replace('-', '_'), 0, 0, w, h),
                            f'Final from Figma · master in reference/figma-final/{sec}', fmt(w, h))))
