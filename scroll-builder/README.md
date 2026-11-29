# Profile visuals builder

Everything visual in the profile README (header, About card, dividers, tech labels,
connect buttons, tagline, footer, Featured Projects scroll) is generated here so that
text is drawn as vector paths and looks identical for every visitor.

## Update the projects

1. Edit `projects.json` (name, url, description, tech, status). Add, remove or reorder freely.
2. Rebuild:

   ```bash
   pip install fonttools pillow
   python scroll-builder/build_scroll.py
   ```

(`python scroll-builder/build_all.py` runs both builders.) `build_scroll.py` rewrites only the block between `<!--FEATURED:START ...-->` and
`<!--FEATURED:END-->` in `README.md`.

## Update the About card or Kakashi

Edit `ABOUT_ROWS` at the top of `build_profile_ui.py`, then:

```bash
python scroll-builder/build_profile_ui.py
```

If `kakashi_peek_transparent.png` is in the repo root, it is embedded in the About card
and animated (rises from behind the card edge, hangs there with a slight tilt, ducks back).
Without it the card is built without the peek. Replace the PNG and rebuild to change him.

## Automatic rebuilds

`.github/workflows/build-scroll.yml` runs both builders when anything in `scroll-builder/`
or the Kakashi PNG changes, and commits the regenerated files. Commit with the Actions
tab enabled for the repo; the first push generates the Kakashi animation by itself.

## Notes

- Fonts (SIL Open Font License) are downloaded into `scroll-builder/fonts/` on the first run and are git-ignored.
- The builders stop with an error if a character is missing from a font instead of drawing a blank.
- Text inside the SVGs is not selectable; each image carries its full text in its `alt` attribute.
