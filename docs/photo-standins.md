# Recipe photos to replace (1)

**For Antigravity.** These recipes were added 2026-12-30 with another drink's
photo as a stand-in. Generate a real one for each and tick it off here.

## How to replace one

1. Generate the image and save it as `static/recipes/<file>` from the table.
   The name must match exactly.
2. That's all. `recipe_image_url()` in `app.py` prefers a file with the
   recipe's own name over the stand-in, so there is **no database change**.
3. **Never overwrite the stand-in files.** They belong to other recipes.
4. Restart the local server to see it (the file list is cached per process).
   `CACHE_VERSION` in `static/sw.js` needs no bump: these are new filenames.
5. Commit the new files by name, then delete the finished rows here.

## Look

Match the existing set; open the stand-in and a few others from
`static/recipes/` first. 480x480 WebP, under about 70 KB. One drink, centred
and whole in frame, on a dark wood bar. Near-black background, one or two
soft candle glows, warm low light. No text, bottles with labels, hands or
people. The garnish and glass must match the recipe, since people make the
drink from the photo.

## The list

| Done | Recipe | File | Stand-in now | What it should show |
|---|---|---|---|---|
| [ ] | Blinker | `blinker.webp` | Brown Derby | Coupe, no ice, cloudy coral-pink, grapefruit twist |

Blinker comes from `import_vodka_whiskey_2026_12.py`. The other 26 of the
original 27 were generated and deployed across 2026-12-30 and 2027-01-01.
When this last photo is done, delete this file and Backlog #26 in `CLAUDE.md`.
