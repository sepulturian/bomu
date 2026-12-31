# Recipe photos to replace (14)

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
| [ ] | Gin Rickey | `gin_rickey.webp` | Ranch Water | Highball, ice, clear and fizzy, lime wedge |
| [ ] | Dry Martini | `dry_martini.webp` | Dirty Martini | Martini glass, no ice, **crystal clear** (not cloudy), one green olive |
| [ ] | Jasmine | `jasmine.webp` | Hemingway Daiquiri | Coupe, no ice, cloudy pale pink, lemon twist |
| [ ] | Enzoni | `enzoni.webp` | Cardinale | Rocks glass, ice, cloudy pinkish red, no garnish |
| [ ] | Gin Basil Smash | `gin_basil_smash.webp` | Southside | Rocks glass, ice, vivid cloudy green, no garnish |
| [ ] | Vodka Collins | `vodka_collins.webp` | Juan Collins | Collins glass, ice, fizzy and nearly clear with a faint lemon haze, lemon slice, no cherry |
| [ ] | French 76 | `french_76.webp` | French 75 (TheCocktailDB) | Champagne flute, no ice, pale gold and fizzy, lemon twist |
| [ ] | Caipiroska | `caipiroska.webp` | Caipirinha (TheCocktailDB) | Rocks glass, crushed ice, cloudy pale green, crushed lime wedges in the drink |
| [ ] | Vodka Basil Smash | `vodka_basil_smash.webp` | Southside | Rocks glass, ice, vivid cloudy green, no garnish |
| [ ] | Vodka Mojito | `vodka_mojito.webp` | Mojito (TheCocktailDB) | Collins glass, crushed ice, clear and lightly fizzy, mint leaves through the ice, mint sprig |
| [ ] | Cablegram | `cablegram.webp` | Horse's Neck | Highball, ice, cloudy light gold and fizzy, lemon slice (not a long peel) |
| [ ] | Presbyterian | `presbyterian.webp` | Horse's Neck | Highball, ice, light gold and fizzy, lemon slice (not a long peel) |
| [ ] | Whiskey Rickey | `whiskey_rickey.webp` | Mamie Taylor | Highball, ice, pale amber and fizzy, lime wedge in the drink |
| [ ] | Blinker | `blinker.webp` | Brown Derby | Coupe, no ice, cloudy coral-pink, grapefruit twist |

Recipes come from `import_mezcal_gin_2026_12.py` (the first 5) and
`import_vodka_whiskey_2026_12.py` (the last 9). The other 13 of the original
27 were generated and deployed on 2026-12-30. When all 14 are done, delete
this file and Backlog #26 in `CLAUDE.md`.
