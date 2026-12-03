# Sonim · Paste from brand library (Figma plugin)

Turns a template copied from the brand template library into native, editable Figma layers:

- one text layer per paragraph, wrapping at its width, with bold, colour and size kept;
- auto layout frames for stacks, rows, grids and text columns, so text edits reflow;
- photos as separate clipped image layers;
- icons, logo and notches as vectors.

Figma's own SVG paste can't do this: it makes one text layer per line and drops mixed weights. The library's
**Copy SVG** button still exists for a quick flat paste.

## Install (once)

1. Unzip `Sonim_Figma_Plugin.zip` (the **Figma plugin** button in the library's top bar).
2. In the Figma **desktop app**, open any design file and choose **Plugins › Development › Import plugin from manifest…**.
3. Pick `manifest.json` from the unzipped folder.

Akzidenz-Grotesk Pro must be installed on the computer. If it is missing, Inter stands in and the plugin says so.

## Use

1. In the library, hover a template and press **Copy for Figma**.
2. In Figma, run **Plugins › Development › Sonim · Paste from brand library**.
3. Click the grey box in the plugin window and press **Ctrl/Cmd + V**.

The template is built to the right of everything on the current page and selected.

## Files

- `code.js`: builds the layers (Figma plugin API).
- `ui.html`: the paste window; decodes the photos and hands them to `code.js`.
- The exporter on the library side is `library/src/figma_export.js`.
