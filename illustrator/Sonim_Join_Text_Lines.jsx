/*  Sonim · Join text lines (Adobe Illustrator script)

    A PDF opened in Illustrator brings every line of text in as its own text object, so paragraphs can't be edited
    or rewrapped. This script joins the lines of each paragraph into one area-text box that wraps like the original:
      - same font, size, colour, bold and red runs (copied character by character from the lines);
      - the box sits where the paragraph was, as wide as its longest line, with the original line spacing;
      - left, centred and right-aligned paragraphs are recognised;
      - single lines (labels, headings that fit on one line, footers) stay as they are.

    Use:  open the PDF in Illustrator, then File › Scripts › Other Script… and pick this file.
          With nothing selected it works on the whole document; select some text first to limit it to that.
          Save a copy first: Illustrator records each change as its own undo step.

    How lines are grouped into a paragraph: they share a font size, start at the same x (or share a centre or a
    right edge), and follow each other at the same line spacing. A bigger gap means a new paragraph. */

#target illustrator

// ---------------------------------------------------------------- grouping (plain ES3, also tested outside Illustrator)
// line: { left, right, base (baseline, y grows downward), size, text, id }
function sonimGroupLines(lines) {
    var TOL = 1.6, i, j, L, P, best, bestGap, g, paras = [], open = [];
    lines = lines.slice(0);
    lines.sort(function (a, b) { return a.base - b.base || a.left - b.left; });
    function aligned(p, l) {
        var last = p.lines[p.lines.length - 1];
        var leftOk = Math.abs(l.left - p.left) <= TOL;
        var centreOk = Math.abs((l.left + l.right) / 2 - (last.left + last.right) / 2) <= TOL;
        var rightOk = Math.abs(l.right - last.right) <= TOL;
        if (p.align === 'left') return leftOk;
        if (p.align === 'center') return centreOk;
        if (p.align === 'right') return rightOk;
        return leftOk || centreOk || rightOk;
    }
    for (i = 0; i < lines.length; i++) {
        L = lines[i]; best = null; bestGap = 1e9;
        for (j = 0; j < open.length; j++) {
            P = open[j];
            var last = P.lines[P.lines.length - 1];
            if (Math.abs(P.size - L.size) > 0.3) continue;
            if (L.left >= last.right + 2 || L.right <= last.left - 2) continue;      // must overlap horizontally
            g = L.base - last.base;
            if (g < L.size * 0.8) continue;
            if (P.lead ? Math.abs(g - P.lead) > 0.75 : g > L.size * 1.75) continue;  // same line spacing as the paragraph
            if (!aligned(P, L)) continue;
            if (g < bestGap) { best = P; bestGap = g; }
        }
        if (best) {
            var prev = best.lines[best.lines.length - 1];
            if (!best.align) {
                if (Math.abs(L.left - best.left) <= TOL) best.align = 'left';
                else if (Math.abs((L.left + L.right) / 2 - (prev.left + prev.right) / 2) <= TOL) best.align = 'center';
                else best.align = 'right';
            }
            if (!best.lead) best.lead = L.base - prev.base;
            best.lines.push(L);
        } else {
            P = { lines: [L], left: L.left, size: L.size, lead: 0, align: '' };
            open.push(P); paras.push(P);
        }
        // a paragraph more than two of its line gaps above the current line can't continue: close it
        for (j = open.length - 1; j >= 0; j--) {
            var lb = open[j].lines[open[j].lines.length - 1].base, lim = (open[j].lead || open[j].size * 1.75) * 2.2;
            if (L.base - lb > lim) open.splice(j, 1);
        }
    }
    return paras;
}
// what goes between two lines: a bold title line over regular text starts a new paragraph in the same box ("\r");
// a line ending in a hyphen or slash continues the word; otherwise a space
function sonimSep(prev, next) {
    if (prev.bold && !next.bold) return '\r';
    if (/[-‐‑\/]$/.test(prev.text.replace(/\s+$/, ''))) return '';
    return ' ';
}
function sonimJoin(a, b, sep) {
    a = a.replace(/\s+$/, ''); b = b.replace(/^\s+/, '');
    if (sep === undefined) sep = /[-‐‑\/]$/.test(a) ? '' : ' ';
    return a + sep + b;
}
// ---------------------------------------------------------------- end of grouping

function sonimRun() {
    if (app.documents.length === 0) { alert('Open the PDF in Illustrator first.'); return; }
    var doc = app.activeDocument;
    var frames = [], i, k;
    function collect(container) {
        var tf = container.textFrames;
        for (i = 0; i < tf.length; i++) frames.push(tf[i]);
    }
    var sel = doc.selection;
    if (sel && sel.length) {
        (function walk(items) {
            for (var n = 0; n < items.length; n++) {
                var it = items[n];
                if (it.typename === 'TextFrame') frames.push(it);
                else if (it.typename === 'GroupItem') walk(it.pageItems);
            }
        })(sel);
    } else {
        for (i = 0; i < doc.textFrames.length; i++) frames.push(doc.textFrames[i]);
    }

    // Fonts. Browser-made PDFs often embed the brand font as an unnamed "Type 3" font, so Illustrator can't tell regular
    // from bold. The most-used font is taken as Regular and any other as Bold, then both are mapped to the installed
    // Akzidenz-Grotesk Pro Regular / Bold (when it is installed). Fonts with a real name keep their own weight.
    var use = {}, fi;
    for (i = 0; i < frames.length; i++) {
        if (frames[i].kind !== TextType.POINTTEXT) continue;
        for (k = 0; k < frames[i].characters.length; k++) { fi = frames[i].characters[k].characterAttributes.textFont.name; use[fi] = (use[fi] || 0) + 1; }
    }
    var dominant = '', most = 0;
    for (fi in use) if (use[fi] > most) { most = use[fi]; dominant = fi; }
    var REG = null, BOLD = null;
    for (i = 0; i < app.textFonts.length; i++) {
        var tfn = app.textFonts[i];
        if (!/akzidenz/i.test(tfn.family) || /cond|ext|light|medium|super|italic|oblique/i.test(tfn.style)) continue;
        if (/^(regular|roman|normal)$/i.test(tfn.style)) REG = tfn;
        if (/^bold$/i.test(tfn.style)) BOLD = tfn;
    }
    function isBold(font) {
        if (/bold|black|heavy/i.test(font.style + ' ' + font.name)) return true;
        if (/regular|roman|book|normal|light/i.test(font.style + ' ' + font.name)) return false;
        return font.name !== dominant;            // unnamed (Type 3) font: anything but the body font is the bold
    }
    function brandFont(font) {
        if (!REG || !BOLD) return font;
        return isBold(font) ? BOLD : REG;
    }

    // describe each one-line point-text frame
    var lines = [], skipped = 0;
    for (i = 0; i < frames.length; i++) {
        var f = frames[i];
        if (f.kind !== TextType.POINTTEXT || f.locked || f.hidden || f.lines.length > 1 || !f.contents.replace(/\s/g, '')) { skipped++; continue; }
        if (f.parent.typename === 'GroupItem' && f.parent.clipped === false) { /* fine */ }
        var gb = f.geometricBounds;                       // [left, top, right, bottom], y up
        var ab = doc.artboards.getActiveArtboardIndex();
        var size = 0, counts = {}, best = 0;
        for (k = 0; k < f.characters.length; k++) {      // dominant size (ignores superscripts)
            var s = Math.round(f.characters[k].characterAttributes.size * 100) / 100;
            counts[s] = (counts[s] || 0) + 1; if (counts[s] > best) { best = counts[s]; size = s; }
        }
        var allBold = true;
        for (k = 0; k < f.characters.length; k++) {
            if (!/\S/.test(f.characters[k].contents)) continue;
            if (!isBold(f.characters[k].characterAttributes.textFont)) { allBold = false; break; }
        }
        lines.push({ left: gb[0], right: gb[2], base: -f.anchor[1], size: size, text: f.contents, bold: allBold, id: i, frame: f, top: gb[1] });
    }
    var paras = sonimGroupLines(lines), joined = 0;

    for (var p = 0; p < paras.length; p++) {
        var P = paras[p];
        if (P.lines.length < 2) continue;
        var first = P.lines[0].frame, minL = 1e9, maxR = -1e9;
        for (k = 0; k < P.lines.length; k++) { minL = Math.min(minL, P.lines[k].left); maxR = Math.max(maxR, P.lines[k].right); }
        var width = (maxR - minL) * 1.02 + 3;
        var left = P.align === 'center' ? (minL + maxR) / 2 - width / 2 : P.align === 'right' ? maxR - width : minL;
        var top = P.lines[0].top;
        var height = P.lead * (P.lines.length + 1) + P.size;

        var holder = first.parent;
        var rect = holder.pathItems.rectangle(top, left, width, height);
        var tf = holder.textFrames.areaText(rect);
        tf.move(first, ElementPlacement.PLACEBEFORE);

        // copy the characters with their formatting, line by line
        var text = '';
        var seps = [''];
        for (k = 1; k < P.lines.length; k++) seps.push(sonimSep(P.lines[k - 1], P.lines[k]));
        for (k = 0; k < P.lines.length; k++) text = k ? sonimJoin(text, P.lines[k].text, seps[k]) : P.lines[k].text.replace(/\s+$/, '');
        tf.contents = text;
        // start from the first line's style everywhere (so the joining spaces match), then copy each character
        try {
            var a0 = first.characters[0].characterAttributes, all = tf.textRange.characterAttributes;
            all.textFont = brandFont(a0.textFont); all.size = P.size; all.fillColor = a0.fillColor; all.tracking = a0.tracking;
        } catch (e) {}
        var pos = 0;
        for (k = 0; k < P.lines.length; k++) {
            var src = P.lines[k].frame, s0 = src.contents.replace(/\s+$/, '').replace(/^\s+/, '');
            var lead = src.contents.length - src.contents.replace(/^\s+/, '').length;
            if (k) pos += seps[k].length;
            for (var c = 0; c < s0.length && pos + c < tf.characters.length; c++) {
                var a = src.characters[lead + c].characterAttributes, b = tf.characters[pos + c].characterAttributes;
                try { b.textFont = brandFont(a.textFont); b.size = a.size; b.fillColor = a.fillColor; b.tracking = a.tracking; b.baselineShift = a.baselineShift; b.horizontalScale = a.horizontalScale; } catch (e) {}
            }
            pos += s0.length;
        }
        // the space characters between lines take the style of the character before them
        var paraAttr = tf.textRange.paragraphAttributes;
        try {
            paraAttr.justification = P.align === 'center' ? Justification.CENTER : P.align === 'right' ? Justification.RIGHT : Justification.LEFT;
            paraAttr.hyphenation = false;
        } catch (e) {}
        try { tf.textRange.characterAttributes.autoLeading = false; tf.textRange.characterAttributes.leading = P.lead; } catch (e) {}
        tf.name = text.substring(0, 40);

        for (k = 0; k < P.lines.length; k++) P.lines[k].frame.remove();
        joined++;
    }
    // one-line text that stayed as it was: give it the brand font too
    var fixed = 0;
    if (REG && BOLD) for (i = 0; i < lines.length; i++) {
        var ln = lines[i].frame; try { if (!ln.parent) continue; } catch (e) { continue; }
        try { for (k = 0; k < ln.characters.length; k++) { var ca = ln.characters[k].characterAttributes; ca.textFont = brandFont(ca.textFont); } fixed++; } catch (e) {}
    }
    alert('Joined ' + joined + ' paragraph' + (joined === 1 ? '' : 's') + ' into single text boxes.\nOne-line text was left as it is.'
        + (REG && BOLD ? '\nText is set in Akzidenz-Grotesk Pro (Regular and Bold).' : '\nAkzidenz-Grotesk Pro is not installed, so the fonts from the PDF were kept.'));
}

if (typeof app !== 'undefined' && app.name && /Illustrator/.test(app.name)) sonimRun();
