# Sonim white paper design rules (from the approved finals)

Source of truth: the client-approved Illustrator finals in `reference/`:

- `Ambulance EMS White Paper V7 01/` (5 pages)
- `Inova and FirstNet Whitepaper V3/` (6 pages)

The values below were measured from those files (Illustrator PDF geometry). They are not estimates.

**Units.** The finals are drawn at 816 × 1056, which is US Letter at 96 dpi. So 1 unit = 1 px = 0.75 pt. CSS in `whitepaper/src/assets/sonim-whitepaper.css` is in pt (px × 0.75).

## 1. Page frame

| Element | Approved value (px · pt) |
|---|---|
| Side margins | 60 · 45. The text column runs from x 60 to 756. |
| Notch (headline anchor) | 12 × 216 · 9 × 162, at the left edge, x 0. Its top aligns with the top of the red label: y ≈ 66 on interior pages, ≈ 370 under a hero photo. Angled ends. One per page. |
| Label → H1 | Label at y 66 (cap top). The H1 starts 17 px lower (y 83). |
| Opening hero photo | Full-bleed top: 334–340 px tall. Label and title start about 36 px below the photo (y ≈ 370). |
| Interior hero photo (optional) | Full-bleed top, 280–285 px. The notch and label move to y ≈ 313–328. |
| Running header (EMS V7 frame) | "Ambulance EMS white paper / 02". 12.5 px, #515151, right-aligned to x 756, baseline y ≈ 38. White over a photo. Not on the closing photo page. |
| Logo (EMS V7 frame) | Bottom-right, about 97 × 42 px (72 pt wide), bottom edge at y ≈ 1030. |
| Footnotes (EMS V7 frame) | Bottom-left at x 60: 9 px on 12 px leading, #515151, number in red. The last baseline sits at y 1028.7. |
| Inova V3 frame (alternative, class `.frame-b`) | No running header. Logo bottom-left, about 80 px wide. "© 2026. Sonim, a NEXA company. All rights reserved. / 01" at 9 px, right-aligned to x 756, baseline y 1026.5. Legal line on the last page: 8 px on 10. |

### Notch (rule, Dec 2026)

**One notch per page, always.** Case studies: page 1 keeps the title's notch, block headings there carry none; on later pages only the first block heading keeps one.

**Notch in image.** When a photo touches the page's left edge and is **at least the notch height plus one margin tall**, the notch moves into the photo.

| Format | Notch | Margin | Photo needs |
|---|---|---|---|
| 1080 post / story | 288 px | 80 px | ≥ 368 px |
| White paper page | 162 pt (216 px) | 45 pt (60 px) | ≥ 207 pt (276 px) |

- **Position:** on the photo's left edge, **white**, **centred vertically on the photo**. The label/headline loses its notch on that page.
- **Full-page photo** (text set on the photo, like a closing page): the notch stays **beside the text**.
- **Shorter photos and inset photos** (not on the left edge) keep the notch beside the label.
- **Horizontal notches** on a panel or photo edge are unchanged.
- **Where it's implemented:**
  - `library/src/gen.py` → `notch_in_image()`, automatic for every coded artboard;
  - white papers: `.page.notch-in-image` + `.img-notch` in `sonim-whitepaper.css`;
  - case studies: `paginate.js` (closing photo) and `sonim-casestudy.css` (one per page);
  - imported finals: `whitepaper/scripts/notch_rule.py`.

### Vertical rhythm (measured in EMS V7)

- **Within a section:** about 19 px (14pt) between label/headline, lead and body.
- **Between sections:** at least about 30 px (s5, 27pt), with a thin rule above the section where one is used.
- **Fill the page:** content runs down to about 17pt above the logo (y ≈ 966 px). Spread leftover space between sections, but never more than about 43pt per gap (V7 gaps run 22–43pt), and never between a lead and the block that belongs to it. On a page with a photo, the photo takes the spare height instead.
  - In code: `.page.v2` with `<div class="grow">` between sections (`Sonim_Radio_Replacement_Whitepaper_V2.html`).
- **Inside containers:** centre icons and captions in tiles and icon rows.
- **Divider rules** sit exactly midway between the blocks they separate (22pt + rule + 22pt). This applies to stretching gaps too.

## 2. Type scale (Akzidenz-Grotesk Pro only)

| Role | px (size / leading) | pt | Weight · tracking | Colour |
|---|---|---|---|---|
| Display (opening title) | 56 / 56 | 42 / 42 | Bold · −0.03em | Black + red key phrase |
| H1 (page headline) | 36 / 36 | 27 / 27 | Bold · −0.025em (−0.018 in Inova) | Black + red key phrase |
| Stat | 50 / 50 | 37.5 | Bold · −0.03em | Red |
| H2 (section / callout title) | 20 / 24 | 15 / 18 | Bold · −0.015em | Black |
| H3 / sub-head / list lead | 16 / 20 | 12 / 15 | Bold · 0 | Black (also white on red) |
| Lead | 16 / 22 | 12 / 16.5 | Regular · 0 | **#515151** |
| Body | 12.5 / 18 | 9.375 / 13.5 | Regular · 0 | Black. Run-ins **bold black**. |
| Label (eyebrow) | 12.5 | 9.375 | Regular · **0** (no tracking) | Red |
| Pull quote (Inova) | 20 / 24 | 15 / 18 | Bold | Black + red, red bar on the left |
| Footnotes · sources | 9 / 12 | 6.75 / 9 | Regular | #515151, numbers red |
| Legal line | 8 / 10 | 6 / 7.5 | Regular | Black |

**Rules**

- Text is in Akzidenz only. The Inova V3 file has a few runs in Arial, a font-substitution slip; they are set in Akzidenz.
- Text colour #231F20 in the files is treated as black. The four brand colours are #CF102D, #000000, #E5ECEE and #FFFFFF, plus #515151 for lead, running header and notes.
- Bold under 16 px only for run-ins, list leads and partner names, at body size (12.5 px).
- Type floor: body 12 px, footnotes 9 px, legal line 8 px. Both audits enforce this.

## 3. Components seen in the finals

- **Callout panel (Rugged Container):** #E5ECEE, about 200–245 px wide, with the side notches. Title 20/24 bold. Checklist with red ticks, or a list with red bars, 12.5/18.
- **Comparison table (EMS p2):**
  - two columns of 333 px with a 30 px arrow gutter;
  - header 42.7 px, black, white 16 px bold;
  - rows 37 px: left #E5ECEE, right #CF102D with white text;
  - thin row dividers.
- **Stats row:** three stats at x 60 / 335 / 566. Number 50/50 red, caption 12.5/18 below. A rule above and below.
- **Use-case / benefit row:** five or three columns. Icon about 34 px, title 16/20 bold, text 12.5/18.
- **Case-study pair (EMS p3):**
  - photos 335 × 185 at y 145;
  - "Case study" label, customer logo;
  - bullets with red dots;
  - Challenge / Solution / Outcome as 16 px bold black heads, outcome list with red bars.
- **Quote band (EMS p3):** a red panel, 696 × 115, kept in V7. Quote 20/24 bold white, attribution 12.5 white. This is the only red block left. The red closing "story" band was removed: the paper ends on a full-bleed photo with the closing message (EMS p5) or on a gray band with the photo (Inova p6).
- **Solution stack (EMS p4):**
  - each row: number in red (16 px bold), a 122 × 107 gray product tile, H2 title, 12.5 description;
  - callouts in a 3-column grid with 26 px icons;
  - rules between rows.
- **Product tiles (Inova p2):** three 224 × 128 gray tiles, caption 12.5 bold below.

## 4. How to apply this to new work

- **New white paper or case study:** build on `whitepaper/src/assets/sonim-whitepaper.css`, whose tokens are these values, with the EMS V7 frame (run head, logo bottom-right, notes bottom-left). Use `.frame-b` on the page for the Inova V3 frame.
- **Long-form case study:** content in `whitepaper/src/case-studies/<name>.html`, then `node whitepaper/scripts/paginate.js`.
- **A new approved final from the client** (Illustrator PDF or .ai): run
  `python3.13 whitepaper/scripts/pdf2html.py <final.pdf> whitepaper/src/<Name>.html <prefix> "<title>"`
  then `node whitepaper/scripts/fit_text.js whitepaper/src/<Name>.html`. This rebuilds every page exactly:
  - live, editable text in the final's size, leading, tracking and line breaks;
  - boxes and vectors;
  - photos cropped as placed.

  Add the page set in `library/src/templates_wpdoc.py`, then rebuild (`make library`) and audit.

  `fit_text.js` prints the tracking per style. Compare it with the table above, and update this file and the CSS tokens if a new final differs.
- **Check against the final:** render (`node whitepaper/scripts/render.js`) and diff against `pdftoppm -r 96`. Mean pixel difference should be about 3–8 per page; anything higher is a real difference.
