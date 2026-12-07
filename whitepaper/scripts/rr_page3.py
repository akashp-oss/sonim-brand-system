"""Radio replacement V1 (designer's Illustrator file) imported by pdf2html.py; page 3 only: the two customer stories
and the rugged band in the blog's own words. Layout, photo, header, panel, icons, notch and frame stay as in V1.
Run after pdf2html.py + fit_text.js (Makefile target `finals`)."""
import re, sys
f = sys.argv[1]
s = open(f).read()
secs = list(re.finditer(r'<section class="page[^"]*"[^>]*>.*?</section>', s, re.S))
p = secs[2].group(0)
L = p.split('\n')
assert 'Customer spotlight' in L[23] and 'Midwest school bus fleet' in L[26] and 'Ultra-rugged' in L[34], 'V1 page 3 layout changed: update p3_blog.py'

def retext(line, text, width=None):
    line = re.sub(r'(<div class="tx"[^>]*>).*(</div>)$', lambda m: m.group(1) + text + m.group(2), line)
    line = line.replace(' white-space: nowrap;', '').replace(' letter-spacing: -0.19px;', '')
    if width: line = re.sub(r'width: [\d.]+px;', f'width: {width}px;', line, count=1)
    return line

# rugged band (blog: "Ultra Rugged Capabilities")
L[34] = retext(L[34], 'Ultra rugged capabilities', 260)
L[17] = retext(L[17], 'Military rated', 200)
L[18] = retext(L[18], 'Aggressively cleaned', 200)
L[19] = retext(L[19], '3-year robust warranty', 200)
L[20] = retext(L[20], 'Tested with industry-leading Rugged Performance Standards in mind.', 160)
L[21] = retext(L[21], 'From simple soap and water to bleach and isopropyl alcohol.', 170)
L[22] = retext(L[22], 'Clean away without worry that you’ll lose your warranty.', 170)

# the two customer stories: drop V1's rewritten bullets / challenge / solution / outcome blocks and their bars
drop = {10, 11, 12, 13, 25, 26, 27, 28, 29, 30, 31, 33, 35, 36, 37, 38, 39, 40, 41}
stories = '''<div class="cs-stories" data-name="Customer stories" style="left:60px;top:338px;width:696px;height:400px">
  <article data-name="Case study 01">
    <div class="label">Case study 01</div>
    <h2 class="h2">Avoiding a $130,000+ LMR upgrade</h2>
    <p>One school bus fleet in the Midwest was facing a proposal of more than <b>$130,000 to expand its existing LMR environment with just two repeaters and radios.</b></p>
    <p>With tight budgets, the district needed a more future-ready alternative at a fraction of the cost. Rather than make another major investment in aging LMR infrastructure, the organization deployed Sonim XP5plus 5G devices with push-to-talk over cellular and interoperability software.</p>
    <p>The solution saved the district <b>tens of thousands of dollars in upfront infrastructure costs</b> while adding encrypted communications, GPS location services, multi-channel communications, cloud-based device management, and coverage beyond traditional radio boundaries.</p>
  </article>
  <article data-name="Case study 02">
    <div class="label">Case study 02</div>
    <h2 class="h2">Cutting nearly $2,600 per device from LMR rental costs</h2>
    <p>For another organization, the cost challenge wasn’t upgrading LMR infrastructure. <b>It was the ongoing expense of renting LMR devices.</b></p>
    <p>A global leader in energy and environmental technologies and services, referred to here as “Company X,” compared its existing LMR rental model against Sonim XP5plus 5G and XP Pro devices.</p>
    <p>The company’s own cost analysis showed a significant financial impact: <b>nearly $2,600 in savings per deployed communication device.</b> At fleet scale, the comparison demonstrated just how quickly the recurring cost of rented LMR devices can add up.</p>
  </article>
</div>'''
out = [l for i, l in enumerate(L) if i not in drop]
out.insert(out.index(L[24]) + 1, stories)
p2 = '\n'.join(out)
s = s[:secs[2].start()] + p2 + s[secs[2].end():]
css = '''  /* page 3: the customer stories in the blog's words (whitepaper/scripts/rr_page3.py), flowing in V1's two columns */
  .page.fx .cs-stories { display: grid; grid-template-columns: 360px 277px; column-gap: 59px; align-items: start; }
  .page.fx .cs-stories .h2 { margin: 4px 0 10px; }
  .page.fx .cs-stories p + p { margin-top: 10px; }
  .page.fx .cs-stories b { font-weight: 700; color: #000; }
</style>'''
if 'cs-stories {' not in s: s = s.replace('</style>', css, 1)
open(f, 'w').write(s)
print('page 3: customer stories set in the blog text')
