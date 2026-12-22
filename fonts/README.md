# Handwriting fonts (single-stroke)

Used by `gcode/letter.py` and the control panel's **Letter** tab. These are SVG *stroke* fonts made for
pen plotters: every letter is one pen line, not an outline, so it draws like real handwriting.

From Evil Mad Scientist's collection, https://gitlab.com/oskay/svg-fonts (fonts made for Hershey Text):

- **EMS fonts** (`EMS*.svg`): stroke versions of Google Fonts by Sheldon B. Michaels, converted by
  Windell H. Oskay. Licensed under the SIL Open Font License (`OFL.txt`); credits are in each file's
  `<metadata>`.
- **Hershey fonts** (`Hershey*.svg`): derived from the work of Dr. A. V. Hershey (public domain).

## Kanji, kana and emoji

The handwriting fonts only have Latin letters; letter.py draws other characters from stroke data:

- `kanjivg_strokes.json.gz`: 6,635 kanji, hiragana, katakana and CJK punctuation from
  **KanjiVG** (https://kanjivg.tagaini.net), © Ulrich Apel and contributors, **CC BY-SA 3.0**.
  Every stroke is one pen line, in the real stroke order.
- `openmoji_strokes.json.gz`: 4,127 emoji (incl. skin tones and combined emoji like 👨‍👩‍👧) from
  **OpenMoji** (https://openmoji.org), black line-art set, **CC BY-SA 4.0**. Flags are only their
  outline (they're colour fields).

Both are converted with `build_stroke_data.py` (needs `pip install svgelements`, only to rebuild).
Share-alike: if you publish drawings made with these characters, credit KanjiVG / OpenMoji.

`_unused/` has fonts that aren't handwriting (left out of the Letter tab's list).
To add a font: put the SVG font here and add a line to `FONT_INFO` in `gcode/letter.py`.
