# v10 "Cut & Paste": design notes

Built on what 2026 trend reports agree on (Creative Bloq, It's Nice That, Adobe, Vistaprint, Print):

- **Tactile, against AI-smooth.** Paper grain, torn edges, tape, stickers, halftone, a few handwritten notes.
  Rough on purpose, but placed on a strict grid.
- **Collage, "distorted cut".** The example posts are photocopies taped on the sheet; the hidden view count is
  literally cut out and replaced by a sticker with our estimate.
- **Expressive condensed display type.** Big Shoulders at full sheet width; the word VIEWS is half covered by a torn
  redaction strip.
- **One electric colour.** Ink black, newsprint paper, electric cobalt for "our model", acid lime only as highlighter.
- **Neo-brutalist structure.** Thick black rules, mono labels, numbered steps, exposed grid.
- **Scientific poster practice.** The conclusion (×2.43) sits big in the middle; text is cut to one line per block.

Content is the v9 lean cut: hook, how it works, every post checked, Brand24 vs us. All numbers come from
`data/processed` through the v5 to v9 helpers.

## Files
- `build_poster.py`: the only poster code. It writes `poster_en` and `poster_pl` (.html, .pdf, .png) and needs Chrome.
- `poster.css`, `fonts/` (OFL licences included), `grain.png`: the style.
- `archive/`: earlier versions v1 to v9, as PDF only. Their code was removed.
