/*  Sonim · Join text lines (Adobe Illustrator script)

    Text from the brand library can reach Illustrator in two ways, and neither rewraps when you edit it:
      - opening a library PDF: every line is its own text object (that is how a browser-made PDF stores text);
      - pasting "Copy SVG": one text object per paragraph, but with a hard line break at the end of every line.
    This script fixes both:
      - separate lines of a paragraph are joined into one area-text box, where the paragraph was, as wide as its longest
        line, with the original line spacing and every character's font, size and colour (bold and red runs kept);
      - multi-line pasted text becomes area text, and the breaks inside a paragraph become spaces again;
      - a bold title line over regular text stays its own paragraph in the same box;
      - single lines (labels, one-line headings, footers) stay as they are;
      - the PDF's unnamed "Type 3" fonts are mapped back to Akzidenz-Grotesk Pro Regular and Bold when it is installed.

    Use:  File › Scripts › Other Script… and pick this file. With nothing selected it works on the whole document;
          select some text first to limit it. Save a copy first: Illustrator records each change as its own undo step.

    Grouping rule for separate lines: same font size, same left edge (or the same centre or right edge), and the same
    line spacing from one line to the next. A bigger gap starts a new paragraph. */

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

    function dominantSize(f) {
        var size = 0, counts = {}, best = 0, k2, sz;
        for (k2 = 0; k2 < f.characters.length; k2++) {          // ignores superscripts
            sz = Math.round(f.characters[k2].characterAttributes.size * 100) / 100;
            counts[sz] = (counts[sz] || 0) + 1; if (counts[sz] > best) { best = counts[sz]; size = sz; }
        }
        return size;
    }
    function lineIsBold(chars) {
        var any = false;
        for (var q = 0; q < chars.length; q++) {
            if (!/\S/.test(chars[q].contents)) continue;
            any = true;
            if (!isBold(chars[q].characterAttributes.textFont)) return false;
        }
        return any;
    }

    // 1) one text object per line (a PDF opened in Illustrator): describe each line
    // 2) one object holding several lines with hard breaks (an SVG pasted into Illustrator): handled in step 2 below
    var lines = [], multi = [], skipped = 0;
    for (i = 0; i < frames.length; i++) {
        var f = frames[i];
        try {
            if (f.kind !== TextType.POINTTEXT || f.locked || f.hidden || !f.contents.replace(/\s/g, '')) { skipped++; continue; }
            if (f.lines.length > 1) { multi.push(f); continue; }
            var gb = f.geometricBounds;                       // [left, top, right, bottom], y up
            var chars = [];
            for (k = 0; k < f.characters.length; k++) chars.push(f.characters[k]);
            lines.push({ left: gb[0], right: gb[2], base: -f.anchor[1], size: dominantSize(f), text: f.contents,
                         bold: lineIsBold(chars), id: i, frame: f, top: gb[1], removed: false });
        } catch (e) { skipped++; }
    }

    // step 1: join the lines of each paragraph into one area-text box
    var paras = sonimGroupLines(lines), joined = 0, failed = 0;
    for (var p = 0; p < paras.length; p++) {
        var P = paras[p];
        if (P.lines.length < 2) continue;
        var tf = null;
        try {
            var first = P.lines[0].frame, minL = 1e9, maxR = -1e9;
            for (k = 0; k < P.lines.length; k++) { minL = Math.min(minL, P.lines[k].left); maxR = Math.max(maxR, P.lines[k].right); }
            var width = (maxR - minL) * 1.02 + 3;
            var left = P.align === 'center' ? (minL + maxR) / 2 - width / 2 : P.align === 'right' ? maxR - width : minL;
            var top = P.lines[0].top;
            var height = P.lead * (P.lines.length + 1) + P.size;

            var holder = first.parent;
            var rect = holder.pathItems.rectangle(top, left, width, height);
            tf = holder.textFrames.areaText(rect);
            tf.move(first, ElementPlacement.PLACEBEFORE);

            var text = '', seps = [''];
            for (k = 1; k < P.lines.length; k++) seps.push(sonimSep(P.lines[k - 1], P.lines[k]));
            for (k = 0; k < P.lines.length; k++) text = k ? sonimJoin(text, P.lines[k].text, seps[k]) : P.lines[k].text.replace(/\s+$/, '');
            tf.contents = text;
            // the first line's style everywhere (so the joining spaces match), then each character's own style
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
                    try {
                        var a = src.characters[lead + c].characterAttributes, b = tf.characters[pos + c].characterAttributes;
                        b.textFont = brandFont(a.textFont); b.size = a.size; b.fillColor = a.fillColor; b.tracking = a.tracking;
                        b.baselineShift = a.baselineShift; b.horizontalScale = a.horizontalScale;
                    } catch (e) {}
                }
                pos += s0.length;
            }
            try {
                var paraAttr = tf.textRange.paragraphAttributes;
                paraAttr.justification = P.align === 'center' ? Justification.CENTER : P.align === 'right' ? Justification.RIGHT : Justification.LEFT;
                paraAttr.hyphenation = false;
            } catch (e) {}
            try { tf.textRange.characterAttributes.autoLeading = false; tf.textRange.characterAttributes.leading = P.lead; } catch (e) {}
            try { tf.name = text.substring(0, 40); } catch (e) {}

            // the new box is in place: now remove the old lines, and remember they are gone
            for (k = 0; k < P.lines.length; k++) { P.lines[k].frame.remove(); P.lines[k].removed = true; }
            joined++;
        } catch (e) {
            failed++;
            try { if (tf) tf.remove(); } catch (e2) {}   // leave this paragraph's original lines untouched
        }
    }

    // step 2: text that came in as one object with a hard break at the end of every line (pasted SVG):
    // make it area text and turn the breaks inside a paragraph back into spaces, so it rewraps when edited
    var reflowed = 0;
    for (i = 0; i < multi.length; i++) {
        var m = multi[i];
        try {
            var area = m.convertPointObjectToAreaObject ? m.convertPointObjectToAreaObject() : null;
            if (!area) { failed++; continue; }
            try { area.textPath.width = area.textPath.width * 1.02 + 3; } catch (e) {}
            // line breaks, last to first: keep one after a bold title line, drop one after a hyphen, else a space
            var cs = area.characters, starts = [0], breaks = [], n;
            for (n = 0; n < cs.length; n++) if (/[\r\n\u0003]/.test(cs[n].contents)) { breaks.push(n); starts.push(n + 1); }
            for (n = breaks.length - 1; n >= 0; n--) {
                var bi = breaks[n], prevChars = [], nextChars = [], q;
                for (q = starts[n]; q < bi; q++) prevChars.push(cs[q]);
                var stop = n + 1 < breaks.length ? breaks[n + 1] : cs.length;
                for (q = bi + 1; q < stop; q++) nextChars.push(cs[q]);
                var prevText = '';
                for (q = 0; q < prevChars.length; q++) prevText += prevChars[q].contents;
                var sep = sonimSep({ text: prevText, bold: lineIsBold(prevChars) }, { bold: lineIsBold(nextChars) });
                if (sep === '\r') continue;
                if (sep === '') cs[bi].remove(); else cs[bi].contents = ' ';
            }
            for (n = 0; n < area.characters.length; n++) { var ca2 = area.characters[n].characterAttributes; ca2.textFont = brandFont(ca2.textFont); }
            reflowed++;
        } catch (e) { failed++; }
    }

    // one-line text that stayed as it was (labels, footers): give it the brand font too.
    // Lines joined in step 1 were deleted: never touch those again (Illustrator: "Object is invalid").
    if (REG && BOLD) for (i = 0; i < lines.length; i++) {
        if (lines[i].removed) continue;
        try {
            var ln = lines[i].frame;
            for (k = 0; k < ln.characters.length; k++) { var ca = ln.characters[k].characterAttributes; ca.textFont = brandFont(ca.textFont); }
        } catch (e) {}
    }
    alert('Joined ' + joined + ' paragraph' + (joined === 1 ? '' : 's') + ' from separate lines'
        + (reflowed ? ', and made ' + reflowed + ' pasted text block' + (reflowed === 1 ? '' : 's') + ' rewrap' : '') + '.'
        + '\nOne-line text was left as it is.'
        + (failed ? '\n' + failed + ' item' + (failed === 1 ? '' : 's') + ' could not be changed and were left as they were.' : '')
        + (REG && BOLD ? '\nText is set in Akzidenz-Grotesk Pro (Regular and Bold).' : '\nAkzidenz-Grotesk Pro is not installed, so the original fonts were kept.'));
}

if (typeof app !== 'undefined' && app.name && /Illustrator/.test(app.name)) sonimRun();
