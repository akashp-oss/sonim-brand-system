# Sonim brand system: working memory

## Source of truth

**Client-approved finals** in `reference/` override anything coded here:

- White papers: `reference/Ambulance EMS White Paper V7 01/` and `reference/Inova and FirstNet Whitepaper V3/` (Illustrator .ai and PDF).
- Radio replacement white paper: three versions, all in the library, with **V3 the latest**.
  - **V3:** `whitepaper/src/Sonim_Radio_Replacement_Whitepaper_V3.html`, 6 pages. The client's file (`reference/Radio Replacement Whitepaper V3/`) is flattened, with every page a picture plus an OCR text layer. It is rebuilt as code from that file: its words and layout, set in Akzidenz (the file used a fallback font).
  - **V2:** 7 pages, the full blog text.
  - **V1:** the designer's version, imported from `reference/Radio Replacement Whitepaper V1/`.
  - All three use the same photos (`assets/img/rr2/`).
  - When the client sends a layout back, start from it and change only what they flag.
- Corporate sustainability report 2026: `reference/CSR Report 2026 V2.2/` (client final, landscape 1088 × 612, live Akzidenz text).
  - Imported page for page as `whitepaper/src/Sonim_CSR_Report_2026.html` (`make finals`: `pdf2html.py` + `fit_text.js`; the importer keeps any page size).
  - In the library: **Reports** section, docset `csr` (`templates_wpdoc.py`, `client=True`).
  - The red hand-drawn underlines and circles on key figures are part of the design, not review marks: keep them.
- Social: `reference/figma-final/` (masters of the Figma posts).

Measured rules: **`docs/whitepaper-design-rules.md`** (page frame, type scale, components). Read it before building any white paper, case study or other long-form print piece.

## Rules learned from client feedback

- **Spacing and type:** follow the approved finals exactly.
  - Body 12.5/18 px, lead 16/22 px in #515151, H1 36/36, display 56/56, labels 12.5 px red with no tracking.
  - Run-ins are bold black, not red.
- **No red blocks** in white papers or case studies, except the quote band (EMS V7 p3) and the red column of a comparison table. Close on a full-bleed photo or a gray band, not a red band.
- **Keep the client's content and layout.** When asked for spacing changes, change spacing only: never the design system, font sizes or page count.
- **Notch:** one per page, always.
  - **Tall photo on the page's left edge** (at least notch + one margin): the notch goes inside it, white, centred vertically, and the text loses its notch.
  - **Full-page photo:** the notch stays beside the text.
  - **Shorter or inset photos:** the notch stays by the label.
  - **Where it's implemented:** automatic in library templates (`gen.py notch_in_image`); white papers use `.notch-in-image` / `.img-notch`; case studies are handled by `paginate.js` + `sonim-casestudy.css`.
- **Make things editable**, never a flat image:
  - live text;
  - auto layout stacks for text that belongs together;
  - separate photo layers;
  - vectors for shapes.

  Figma posters: `library/src/templates_figma.py` (layer data in `library/src/figma/`). Illustrator finals: `whitepaper/scripts/pdf2html.py` + `fit_text.js`.

  Library exports (hover tools on every template):
  - **Copy for Figma** (`library/src/figma_export.js` + the plugin in `figma-plugin/`): one text layer per paragraph, auto layout, separate photos. Figma's own SVG paste splits text per line and drops bold, so plain **Copy SVG** is only the quick flat option.
  - **Word** (white papers and case studies; `library/src/word_export.js`): the whole paper's text, headings and photos as an editable .docx. It carries the content, not the layout.
  - **Illustrator** (`illustrator/Sonim_Join_Text_Lines.jsx`, top-bar download). Open a library PDF, or paste Copy SVG, then run the script:
    - it joins each paragraph's separate lines into one area-text box (a browser PDF stores one text object per line);
    - it turns pasted multi-line text into area text, removing the hard line breaks inside paragraphs;
    - it maps the PDF's unnamed Type 3 fonts back to Akzidenz-Grotesk Pro Regular and Bold.
    - **Never touch a text frame after `remove()`:** Illustrator throws error 45, "Object is invalid", even inside try/catch.
- **Content from a source (blog, docx, brief): use its words.** Shorten by cutting, never by rewriting. Don't add facts, comparison tables, stats or use cases the source doesn't have, even if an older template had them. Older templates are layout inspiration only. Headings are the source's headings, or phrases lifted from the section they open.
- **Document versions in the library:** each white paper or case study is one set (`DOCSETS` in `library/src/templates_wpdoc.py`), shown as a collapsed cover card with a version dropdown. The newest version comes first and is the default, and the card expands to show every page.
  - To add a version: build its pages with `pages(...)` and add it to the set's list. **Never replace a version.**
- **Library organization:** sections by format (Social posts, Carousels, Landscape posts, Stories…), not by product. There is a search box and a device filter (XP3plus 5G, XP5plus 5G, XP Pro, XP Pro Thermal, MegaConnect).
- **Brand basics:**
  - Akzidenz-Grotesk Pro only, in every artwork, including imported client Figma posts (their Inter/Roboto/Arial/Alumni Sans map to Akzidenz in `templates_figma.py`, with narrow fonts scaled so the line breaks hold);
  - colours #CF102D, #000000, #E5ECEE, #FFFFFF (plus #515151 for lead and notes);
  - sentence case;
  - carrier names as text, no third-party logos unless supplied;
  - no URLs on social artwork.

## Commands

| Command | What it does |
|---|---|
| `python3.13 library/src/build.py` | Builds the brand template library: `library/dist/Sonim_Brand_Template_Library.html` |
| `node library/src/audit.js` / `node whitepaper/scripts/audit.js` | Layout audits; must report 0 findings |
| `make whitepaper` | Renders the PDFs into `whitepaper/dist/` |
| `make finals` | Re-imports the approved Illustrator finals |
| `node whitepaper/scripts/paginate.js whitepaper/src/case-studies/<name>.html` | Flows a long-form case study onto pages |

Environment notes:

- Use `python3.13`, not `python3`. pymupdf lives in the user site, so don't run it with `-I`.
- Playwright 1.63 is preinstalled; don't reinstall browsers.
