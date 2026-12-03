/* Sonim · Paste from brand library (Figma plugin).
   In the brand template library, hover a template and press "Copy for Figma". Run this plugin in Figma and press
   Ctrl/Cmd + V in its window. It builds the template as native, editable layers:
     - one text layer per paragraph (wraps at its width; bold, colour and size runs kept);
     - auto layout frames for stacks, rows, grids and text columns, so edits reflow;
     - photos as separate clipped image layers; icons, logo and notches as vectors.
   Fonts: Akzidenz-Grotesk Pro must be installed. If it is missing, Inter stands in and the plugin says so. */

const BUILD_FONTS = {};
const WEIGHT_NAMES = { 100: ['Thin', 'Hairline'], 200: ['ExtraLight', 'Extra Light', 'UltraLight'], 300: ['Light'], 400: ['Regular', 'Roman', 'Normal', 'Book'],
  500: ['Medium'], 600: ['SemiBold', 'Semi Bold', 'Demi', 'DemiBold'], 700: ['Bold'], 800: ['ExtraBold', 'Extra Bold', 'Heavy'], 900: ['Black', 'Super'] };

async function resolveFonts(tree) {
  const want = new Map();
  (function walk(n) { (n.runs || []).forEach(r => want.set(r.family + '|' + r.weight + '|' + !!r.italic, r)); (n.kids || []).forEach(walk); })(tree);
  const all = await figma.listAvailableFontsAsync();
  const byFam = {}; all.forEach(f => { (byFam[f.fontName.family.toLowerCase()] = byFam[f.fontName.family.toLowerCase()] || []).push(f.fontName.style); });
  const missing = new Set();
  for (const [key, r] of want) {
    let family = r.family, styles = byFam[family.toLowerCase()];
    if (!styles) { missing.add(family); family = 'Inter'; styles = byFam['inter'] || ['Regular', 'Bold']; }
    else family = all.find(f => f.fontName.family.toLowerCase() === r.family.toLowerCase()).fontName.family;
    const w = Math.round(r.weight / 100) * 100, names = (WEIGHT_NAMES[w] || ['Regular']);
    const ital = s => /italic|oblique/i.test(s);
    let style = styles.find(s => names.some(n => s.replace(/ ?(Italic|Oblique)/i, '').toLowerCase() === n.toLowerCase()) && ital(s) === !!r.italic)
      || styles.find(s => names.some(n => s.toLowerCase().includes(n.toLowerCase())) && ital(s) === !!r.italic)
      || (w >= 600 ? styles.find(s => /bold/i.test(s) && !ital(s)) : styles.find(s => /regular|roman|book|normal/i.test(s)))
      || styles[0];
    const fn = { family, style };
    await figma.loadFontAsync(fn);
    BUILD_FONTS[key] = fn;
  }
  return [...missing];
}

const solid = c => ({ type: 'SOLID', color: { r: c.r, g: c.g, b: c.b }, opacity: c.a == null ? 1 : c.a });

async function buildNode(n, parent, pa, images) {
  let node;
  const inAL = parent.type !== 'PAGE' && 'layoutMode' in parent && parent.layoutMode !== 'NONE';
  if (n.t === 'frame' || n.t === 'spacer') {
    node = figma.createFrame(); node.name = n.name || 'Frame'; node.fills = n.fill ? [solid(n.fill)] : [];
    node.clipsContent = !!n.clip;
    if (n.radius) node.cornerRadius = n.radius;
    if (n.t === 'spacer') { node.resize(n.dir === 'V' ? 1 : n.size, n.dir === 'V' ? n.size : 1); }
    else node.resize(Math.max(n.w, 0.01), Math.max(n.h, 0.01));
    if (n.stroke && n.stroke.color) {
      node.strokes = [solid(n.stroke.color)]; node.strokeAlign = 'INSIDE';
      const [t, r, b, l] = n.stroke.w; node.strokeTopWeight = t; node.strokeRightWeight = r; node.strokeBottomWeight = b; node.strokeLeftWeight = l;
    }
  } else if (n.t === 'text') {
    node = figma.createText();
    const first = n.runs[0];
    node.fontName = BUILD_FONTS[first.family + '|' + first.weight + '|' + !!first.italic];
    node.characters = n.chars;
    for (const r of n.runs) {
      if (r.e <= r.s) continue;
      node.setRangeFontName(r.s, r.e, BUILD_FONTS[r.family + '|' + r.weight + '|' + !!r.italic]);
      node.setRangeFontSize(r.s, r.e, Math.max(1, r.size));
      node.setRangeLineHeight(r.s, r.e, { unit: 'PIXELS', value: r.lh });
      node.setRangeLetterSpacing(r.s, r.e, { unit: 'PIXELS', value: r.ls || 0 });
      node.setRangeFills(r.s, r.e, [solid(r.color)]);
      if (r.underline) node.setRangeTextDecoration(r.s, r.e, 'UNDERLINE');
    }
    node.textAlignHorizontal = n.align || 'LEFT';
    node.name = n.name || n.chars.slice(0, 40);
    // one-line text placed freely (footers, labels on photos) sizes to its content and keeps its alignment edge
    if (n.autoW || (n.single && (n.abs || parent.type === 'PAGE' || !('layoutMode' in parent) || parent.layoutMode === 'NONE'))) {
      node.textAutoResize = 'WIDTH_AND_HEIGHT';
      if (n.align === 'RIGHT') n.x = n.x + n.w - node.width; else if (n.align === 'CENTER') n.x = n.x + (n.w - node.width) / 2;
    }
    else { node.textAutoResize = 'HEIGHT'; node.resize(Math.max(1, n.w + 1), Math.max(1, n.h)); }
  } else if (n.t === 'image') {
    node = figma.createFrame(); node.name = n.name || 'Photo'; node.fills = []; node.clipsContent = true; node.resize(Math.max(n.w, 1), Math.max(n.h, 1));
    const img = figma.createRectangle(); img.name = 'Image'; img.resize(Math.max(n.iw, 1), Math.max(n.ih, 1));
    const bytes = images && images[n.src];
    img.fills = bytes ? [{ type: 'IMAGE', imageHash: figma.createImage(bytes).hash, scaleMode: 'FILL' }] : [{ type: 'SOLID', color: { r: .898, g: .925, b: .933 } }];
    node.appendChild(img); img.x = n.ix - n.x; img.y = n.iy - n.y;
  } else if (n.t === 'svg') {
    node = figma.createNodeFromSvg(n.svg); node.name = n.name || 'Vector';
    if (Math.abs(node.width - n.w) > .5 || Math.abs(node.height - n.h) > .5) node.resize(Math.max(n.w, .01), Math.max(n.h, .01));
  } else if (n.t === 'poly') {
    node = figma.createVector(); node.name = n.name || 'Shape';
    node.vectorPaths = [{ windingRule: 'NONZERO', data: n.pts.map((p, i) => (i ? 'L ' : 'M ') + p[0] + ' ' + p[1]).join(' ') + ' Z' }];
    node.fills = [solid(n.fill)];
  } else return null;

  parent.appendChild(node);

  if (n.al && node.type === 'FRAME') {
    node.layoutMode = n.al.dir === 'V' ? 'VERTICAL' : 'HORIZONTAL';
    node.itemSpacing = n.al.gap || 0;
    const p = n.pad || [0, 0, 0, 0]; node.paddingTop = p[0]; node.paddingRight = p[1]; node.paddingBottom = p[2]; node.paddingLeft = p[3];
    node.primaryAxisSizingMode = n.al.hug ? 'AUTO' : 'FIXED';
    node.counterAxisSizingMode = 'FIXED';
    node.counterAxisAlignItems = 'MIN';
  }
  for (const k of n.kids || []) await buildNode(k, node, n, images);

  // place in the parent
  if (inAL && !n.abs) {
    const vertical = parent.layoutMode === 'VERTICAL';
    if (n.t === 'spacer') { if (vertical) node.layoutSizingHorizontal = 'FILL'; else node.layoutSizingVertical = 'FILL'; }
    else {
      if (n.fillCross) { if (vertical) node.layoutSizingHorizontal = 'FILL'; else node.layoutSizingVertical = 'FILL'; }
      if (n.fillMain) { if (vertical) node.layoutSizingVertical = 'FILL'; else node.layoutSizingHorizontal = 'FILL'; }
      if (n.t === 'text' && !n.autoW) node.layoutSizingVertical = 'HUG';
      if (n.al && n.al.hug && node.type === 'FRAME') { if (n.al.dir === 'V') node.layoutSizingVertical = 'HUG'; else node.layoutSizingHorizontal = 'HUG'; }
    }
  } else {
    if (inAL) node.layoutPositioning = 'ABSOLUTE';
    if (parent.type !== 'PAGE') { node.x = n.x - pa.x; node.y = n.y - pa.y; }
  }
  return node;
}

async function buildTree(data, images) {
  const tree = data.root;
  const missing = await resolveFonts(tree);
  const page = figma.currentPage;
  const root = await buildNode(tree, page, { x: 0, y: 0 }, images);
  const right = page.children.filter(c => c !== root).reduce((m, c) => Math.max(m, c.x + c.width), 0);
  root.x = right + 120; root.y = 0;
  figma.currentPage.selection = [root];
  figma.viewport.scrollAndZoomIntoView([root]);
  return { id: root.id, name: root.name, missing };
}

if (typeof __html__ !== 'undefined') {
  figma.showUI(__html__, { width: 340, height: 230 });
  figma.ui.onmessage = async msg => {
    if (msg.type !== 'build') return;
    try {
      const data = JSON.parse(msg.json);
      const images = {}; for (const [k, v] of Object.entries(msg.images || {})) images[k] = new Uint8Array(v);
      const r = await buildTree(data, images);
      figma.ui.postMessage({ type: 'done', text: `Built “${r.name}”.` + (r.missing.length ? ` Font missing: ${r.missing.join(', ')}, so Inter stands in. Install it and re-paste.` : '') });
    } catch (e) { figma.ui.postMessage({ type: 'error', text: String(e && e.message || e) }); }
  };
}
