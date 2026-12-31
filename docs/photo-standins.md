# Recipe photos to replace (27)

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
| [ ] | Mezcal Margarita | `mezcal_margarita.webp` | Tommy's Margarita | Rocks glass, ice, pale cloudy yellow-green, half salt rim, lime wedge |
| [ ] | Mezcal Paloma | `mezcal_paloma.webp` | Paloma (TheCocktailDB) | Highball, ice, fizzy pale pink, lime wedge |
| [ ] | Mezcal Mule | `mezcal_mule.webp` | Mexican Mule | Copper mug, ice, lime wedge, no mint |
| [ ] | Medicina Latina | `medicina_latina.webp` | Gold Rush | Rocks glass, one large cube, cloudy pale gold, candied ginger |
| [ ] | Maximilian Affair | `maximilian_affair.webp` | Between the Sheets | Coupe, no ice, light amber-rose, lemon twist |
| [ ] | Single Village Fix | `single_village_fix.webp` | Matador | Coupe, no ice, cloudy pale yellow, no garnish |
| [ ] | Naked and Famous | `naked_and_famous.webp` | Paper Plane | Coupe, no ice, cloudy peach-orange, no garnish |
| [ ] | Division Bell | `division_bell.webp` | Siesta | Coupe, no ice, cloudy coral-orange, no garnish (the peel is discarded) |
| [ ] | Mezcal Last Word | `mezcal_last_word.webp` | Gimlet | Coupe, no ice, cloudy pale green, no garnish |
| [ ] | Gin Rickey | `gin_rickey.webp` | Ranch Water | Highball, ice, clear and fizzy, lime wedge |
| [ ] | Gin Fizz | `gin_fizz.webp` | Juan Collins | Highball, **no ice**, cloudy pale lemon with a light fizzy top, lemon slice |
| [ ] | Gin & It | `gin_it.webp` | Hanky Panky | Coupe, no ice, clear light reddish amber, lemon twist |
| [ ] | Dry Martini | `dry_martini.webp` | Dirty Martini | Martini glass, no ice, **crystal clear** (not cloudy), one green olive |
| [ ] | Bronx | `bronx.webp` | Bee's Knees | Coupe, no ice, cloudy soft orange, orange twist |
| [ ] | Jasmine | `jasmine.webp` | Hemingway Daiquiri | Coupe, no ice, cloudy pale pink, lemon twist |
| [ ] | Enzoni | `enzoni.webp` | Cardinale | Rocks glass, ice, cloudy pinkish red, no garnish |
| [ ] | Gin Basil Smash | `gin_basil_smash.webp` | Southside | Rocks glass, ice, vivid cloudy green, no garnish |
| [ ] | Vodka Collins | `vodka_collins.webp` | Juan Collins | Collins glass, ice, fizzy and nearly clear with a faint lemon haze, lemon slice, no cherry |
| [ ] | French 76 | `french_76.webp` | French 75 (TheCocktailDB) | Champagne flute, no ice, pale gold and fizzy, lemon twist |
| [ ] | Caipiroska | `caipiroska.webp` | Caipirinha (TheCocktailDB) | Rocks glass, crushed ice, cloudy pale green, crushed lime wedges in the drink |
| [ ] | Vodka Basil Smash | `vodka_basil_smash.webp` | Southside | Rocks glass, ice, vivid cloudy green, no garnish |
| [ ] | Vodka Mojito | `vodka_mojito.webp` | Mojito (TheCocktailDB) | Collins glass, crushed ice, clear and lightly fizzy, mint leaves through the ice, mint sprig |
| [ ] | Japanese Highball | `japanese_highball.webp` | Scotch Highball | Tall thin highball, ice to the brim, very pale gold, lots of fine bubbles, lemon twist |
| [ ] | Cablegram | `cablegram.webp` | Horse's Neck | Highball, ice, cloudy light gold and fizzy, lemon slice (not a long peel) |
| [ ] | Presbyterian | `presbyterian.webp` | Horse's Neck | Highball, ice, light gold and fizzy, lemon slice (not a long peel) |
| [ ] | Whiskey Rickey | `whiskey_rickey.webp` | Mamie Taylor | Highball, ice, pale amber and fizzy, lime wedge in the drink |
| [ ] | Blinker | `blinker.webp` | Brown Derby | Coupe, no ice, cloudy coral-pink, grapefruit twist |

Recipes come from `import_mezcal_gin_2026_12.py` (the first 17) and
`import_vodka_whiskey_2026_12.py` (the last 10). When all 27 are done, delete
this file and Backlog #26 in `CLAUDE.md`.
