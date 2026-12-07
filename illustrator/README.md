# Sonim · Join text lines (Illustrator script)

When you open a PDF from the brand library in Illustrator, every line of text arrives as its own text object. This script joins the lines of each paragraph into one area-text box that rewraps when you edit it.

## What it does

- **Paragraphs:** lines that share a size, start at the same x (or share a centre or right edge) and follow at the same line spacing become one box. It sits where the paragraph was and keeps its line spacing.
- **Formatting:** bold and red words are copied character by character.
- **Bold titles:** a bold title line with text under it (feature lists, callouts) becomes two paragraphs in one box.
- **Fonts:** browser-made PDFs embed Akzidenz as unnamed "Type 3" fonts. The script maps them back to the installed **Akzidenz-Grotesk Pro** Regular and Bold. One-line text such as labels and footers keeps its position but gets the brand font too.

## Use

1. Open the PDF in Illustrator (File › Open). Save a copy first: Illustrator records each change as its own undo step.
2. Run **File › Scripts › Other Script…** and pick `Sonim_Join_Text_Lines.jsx`.
3. With nothing selected it works on the whole document. Select some text first to limit it.

## Limits

- A paragraph that continues into the next column becomes two boxes, one per column.
- Illustrator has no auto layout: a box that grows doesn't push the blocks under it.
- Akzidenz-Grotesk Pro must be installed for the font mapping. Without it the PDF's own fonts are kept.
