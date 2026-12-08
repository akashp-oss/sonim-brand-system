# Sonim · Join text lines (Illustrator script)

Text from the brand library can reach Illustrator in two ways, and neither one rewraps when you edit it:

- **Opening a library PDF:** every line arrives as its own text object. That's how a browser-made PDF stores text, on Mac and Windows alike.
- **Pasting "Copy SVG":** one text object per paragraph, but with a hard line break at the end of every line.

## What it does

- **Separate lines** (PDF): the lines of each paragraph become one area-text box. A paragraph is lines that share a size, start at the same edge (or share a centre or right edge), and follow at the same line spacing. The box sits where the paragraph was and keeps its line spacing. Bold and red words are copied character by character.
- **Pasted SVG text:** multi-line text becomes area text, and the line breaks inside a paragraph turn back into spaces.
- **Bold titles:** a bold title line with text under it (feature lists, callouts) stays its own paragraph in the same box.
- **Fonts:** browser-made PDFs embed Akzidenz as unnamed "Type 3" fonts. The script maps them back to the installed **Akzidenz-Grotesk Pro** Regular and Bold.
- **Problems:** if something can't be changed, it's left as it was and counted in the final message. The script doesn't stop.

## Use

1. Open the PDF in Illustrator (File › Open). Save a copy first: Illustrator records each change as its own undo step.
2. Run **File › Scripts › Other Script…** and pick `Sonim_Join_Text_Lines.jsx`.
3. With nothing selected it works on the whole document. Select some text first to limit it.

## Limits

- A paragraph that continues into the next column becomes two boxes, one per column.
- Illustrator has no auto layout: a box that grows doesn't push the blocks under it.
- Akzidenz-Grotesk Pro must be installed for the font mapping. Without it the PDF's own fonts are kept.
