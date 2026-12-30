#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mezcal and gin expansion: 17 recipes and 3 new Mixers rows (2026-12-30).

    python import_mezcal_gin_2026_12.py                        # dry run, bomu.db
    python import_mezcal_gin_2026_12.py --commit               # write bomu.db
    python import_mezcal_gin_2026_12.py --db copy.db --commit  # write a copy
    python import_mezcal_gin_2026_12.py --postgres             # dry run, Neon
    python import_mezcal_gin_2026_12.py --postgres --commit    # write Neon

WHY
---
Mezcal had 2 recipes against 26 for gin, and there was no gin martini at all
(Dirty Martini and Vodka Martini are both vodka). Aaron picked the list.

NEW MIXERS ROWS
---------------
A new row starts unticked for every existing user, so each has to earn it:
  Fresh basil      the Gin Basil Smash is an IBA drink and basil is the drink
  Green grapes     the Enzoni is muddled grapes, with no substitute
  Pineapple syrup  the Single Village Fix; pineapple juice is too thin to
                   stand in for it, so it can't share the juice row

PHOTOS
------
`image_url` points at a similar drink's photo as a STAND-IN. recipe_image_url()
prefers static/recipes/<slug>.webp, so saving a real photo under that name
replaces the stand-in with no database change. See CLAUDE.md, Backlog #26.

SAFETY: dry run by default; refuses to run beside SQLite side files or on any
validation problem; one transaction; recipes matched on name, so a re-run is a
no-op. About and tip copy comes from about_text.py.
"""

import argparse
import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from about_text import ABOUT  # noqa: E402

DB_PATH = str(ROOT / "bomu.db")
MARKER = "[BOMU_REWRITTEN_v1]"
SOURCE = "manual_verified"

NEW_INGREDIENTS = [
    ("Fresh basil", "garnish"),
    ("Green grapes", "garnish"),
    ("Pineapple syrup", "auto"),
]


def bottle(name, measure, bottle_type, notes=None):
    return (name, measure, "bottle_type", bottle_type, None, notes)


def mixer(name, measure, ingredient, notes=None):
    return (name, measure, "ingredient", None, ingredient, notes)


def extra(name, measure, ingredient=None, notes="garnish"):
    return (name, measure, "optional", None, ingredient, notes)


LIME, LEMON = "Lime juice (fresh)", "Lemon juice (fresh)"
SODA = "Soda water / club soda"
LOCAL = "/static/recipes/{}.webp"

# name, glass, stand-in photo, source_url, steps, ingredients
RECIPES = [
    # ------------------------------ MEZCAL --------------------------------
    ("Mezcal Margarita", "Rocks glass", LOCAL.format("tommys_margarita"),
     "https://www.diffordsguide.com/cocktails/recipe/8709/tommys-mezcal-margarita",
     ["Add 2 oz mezcal, 1 oz lime juice, and 1/2 oz agave syrup to a shaker with ice.",
      "Shake hard until the tin is frosty.",
      "Strain over fresh ice in a rocks glass, salting half the rim first if you like.",
      "Garnish with a lime wedge if you have one."],
     [bottle("Mezcal", "2 oz", "mezcal"),
      mixer("Lime juice", "1 oz", LIME),
      mixer("Agave syrup", "1/2 oz", "Agave syrup"),
      extra("Salt", "half the rim", "Salt", "for the rim"),
      extra("Lime wedge", "1", "Limes")]),

    ("Mezcal Paloma", "Highball glass",
     "https://www.thecocktaildb.com/images/media/drink/samm5j1513706393.jpg",
     "https://thedailymeal.com/recipes/paloma-cocktail-recipe-0/",
     ["Fill a highball glass with ice.",
      "Pour in 2 oz mezcal, 2 oz grapefruit juice, and 1/2 oz lime juice.",
      "Taste it. If the grapefruit is sharp, stir in up to 1/4 oz agave syrup.",
      "Top with 2 oz soda water and give it one slow stir.",
      "Garnish with a lime wedge if you have one."],
     [bottle("Mezcal", "2 oz", "mezcal"),
      mixer("Grapefruit juice", "2 oz", "Grapefruit juice"),
      mixer("Lime juice", "1/2 oz", LIME),
      mixer("Soda water", "2 oz, to top", SODA),
      extra("Agave syrup", "up to 1/4 oz", "Agave syrup", "to taste"),
      extra("Lime wedge", "1", "Limes")]),

    ("Mezcal Mule", "Copper mug", LOCAL.format("mexican_mule"),
     "https://www.mezcalistas.com/?p=86501",
     ["Add 2 oz mezcal, 1 oz lime juice, and 1/2 oz simple syrup to a shaker with ice.",
      "Shake until cold, then strain into a copper mug full of fresh ice.",
      "Top with 3 oz ginger beer and stir once.",
      "Garnish with a lime wedge if you have one."],
     [bottle("Mezcal", "2 oz", "mezcal"),
      mixer("Lime juice", "1 oz", LIME),
      mixer("Simple syrup", "1/2 oz", "Simple syrup"),
      mixer("Ginger beer", "3 oz, to top", "Ginger beer"),
      extra("Lime wedge", "1", "Limes")]),

    ("Medicina Latina", "Rocks glass", LOCAL.format("gold_rush"),
     "https://cocktailpartyapp.com/drinks/medicina-latina",
     ["Add 2 oz tequila, 3/4 oz lime juice, 1/2 oz honey syrup, and 1/2 oz ginger syrup "
      "to a shaker with ice.",
      "Shake hard, then strain over a large ice cube in a rocks glass.",
      "Float 1 tsp mezcal over the top.",
      "Garnish with candied ginger if you have it."],
     [bottle("Tequila", "2 oz", "tequila", "blanco or reposado"),
      mixer("Lime juice", "3/4 oz", LIME),
      mixer("Honey syrup", "1/2 oz", "Honey", "honey stirred with an equal part of warm water"),
      mixer("Ginger syrup", "1/2 oz", "Ginger syrup"),
      bottle("Mezcal", "1 tsp", "mezcal", "floated on top"),
      extra("Candied ginger", "1 piece")]),

    ("Maximilian Affair", "Coupe", LOCAL.format("between_the_sheets"),
     "https://imbibemagazine.com/recipe/maximillian-affair-recipe",
     ["Add 1 oz mezcal, 1 oz elderflower liqueur, 1/2 oz sweet vermouth, and 1/4 oz "
      "lemon juice to a shaker with ice.",
      "Shake until cold and strain into a chilled coupe.",
      "Twist a strip of lemon peel over the top if you have one, then drop it in."],
     [bottle("Mezcal", "1 oz", "mezcal"),
      bottle("Elderflower Liqueur", "1 oz", "liqueur"),
      bottle("Sweet Vermouth", "1/2 oz", "vermouth_sweet", "Punt e Mes in the original"),
      mixer("Lemon juice", "1/4 oz", LEMON),
      extra("Lemon twist", "1", "Lemons")]),

    ("Single Village Fix", "Coupe", LOCAL.format("matador"),
     "https://www.diffordsguide.com/cocktails/recipe/14829/single-village-fix",
     ["Add 1 1/2 oz mezcal, 3/4 oz lime juice, and 1/2 oz pineapple syrup to a shaker with ice.",
      "Shake hard until the tin is frosty.",
      "Strain through a fine strainer into a chilled coupe."],
     [bottle("Mezcal", "1 1/2 oz", "mezcal"),
      mixer("Lime juice", "3/4 oz", LIME),
      mixer("Pineapple syrup", "1/2 oz", "Pineapple syrup")]),

    ("Naked and Famous", "Coupe", LOCAL.format("paper_plane"),
     "https://www.iba-world.com/naked",
     ["Add 3/4 oz each of mezcal, yellow Chartreuse, Aperol, and lime juice to a shaker with ice.",
      "Shake until cold.",
      "Strain into a chilled coupe."],
     [bottle("Mezcal", "3/4 oz", "mezcal"),
      bottle("Yellow Chartreuse", "3/4 oz", "liqueur"),
      bottle("Aperol", "3/4 oz", "liqueur"),
      mixer("Lime juice", "3/4 oz", LIME)]),

    ("Division Bell", "Coupe", LOCAL.format("siesta"),
     "https://punchdrink.com/recipes/division-bell/",
     ["Add 1 oz mezcal, 3/4 oz Aperol, 1/2 oz maraschino liqueur, and 3/4 oz lime juice "
      "to a shaker with ice.",
      "Shake until cold and strain into a chilled coupe.",
      "Twist a strip of grapefruit peel over the top if you have one, then throw the peel away."],
     [bottle("Mezcal", "1 oz", "mezcal"),
      bottle("Aperol", "3/4 oz", "liqueur"),
      bottle("Maraschino Liqueur", "1/2 oz", "liqueur"),
      mixer("Lime juice", "3/4 oz", LIME),
      extra("Grapefruit twist", "1")]),

    ("Mezcal Last Word", "Coupe", LOCAL.format("gimlet"),
     "https://www.theinfatuation.com/cocktails/c/how-to-make-a-mezcal-last-word",
     ["Add 3/4 oz each of mezcal, green Chartreuse, maraschino liqueur, and lime juice "
      "to a shaker with ice.",
      "Shake until cold.",
      "Strain into a chilled coupe."],
     [bottle("Mezcal", "3/4 oz", "mezcal"),
      bottle("Green Chartreuse", "3/4 oz", "liqueur"),
      bottle("Maraschino Liqueur", "3/4 oz", "liqueur"),
      mixer("Lime juice", "3/4 oz", LIME)]),

    # ------------------------------- GIN ----------------------------------
    ("Gin Rickey", "Highball glass", LOCAL.format("ranch_water"),
     "https://imbibemagazine.com/recipe/gin-rickey",
     ["Fill a highball glass with ice.",
      "Pour in 2 oz gin and 3/4 oz lime juice.",
      "Top with 4 oz soda water and stir once.",
      "Garnish with a lime wedge if you have one."],
     [bottle("Gin", "2 oz", "gin"),
      mixer("Lime juice", "3/4 oz", LIME),
      mixer("Soda water", "4 oz, to top", SODA),
      extra("Lime wedge", "1", "Limes")]),

    ("Gin Fizz", "Highball glass", LOCAL.format("juan_collins"),
     "https://iba-world.com/gin-fizz/",
     ["Add 1 1/2 oz gin, 1 oz lemon juice, and 2 tsp simple syrup to a shaker with ice.",
      "Shake hard until the tin is frosty.",
      "Strain into a chilled highball glass with no ice.",
      "Top with 2 to 3 oz cold soda water and drink it while it's lively.",
      "Garnish with a lemon slice if you have one."],
     [bottle("Gin", "1 1/2 oz", "gin"),
      mixer("Lemon juice", "1 oz", LEMON),
      mixer("Simple syrup", "2 tsp", "Simple syrup"),
      mixer("Soda water", "2 to 3 oz, to top", SODA),
      extra("Lemon slice", "1", "Lemons")]),

    ("Gin & It", "Coupe", LOCAL.format("hanky_panky"),
     "https://www.diffordsguide.com/cocktails/recipe/833/gin-and-it",
     ["Add 1 3/4 oz gin, 3/4 oz sweet vermouth, and 1 dash of orange bitters to a mixing "
      "glass with ice.",
      "Stir for about 30 seconds, until properly cold.",
      "Strain into a chilled coupe.",
      "Twist a strip of lemon peel over the top if you have one."],
     [bottle("Gin", "1 3/4 oz", "gin"),
      bottle("Sweet Vermouth", "3/4 oz", "vermouth_sweet"),
      mixer("Orange bitters", "1 dash", "Orange bitters"),
      extra("Lemon twist", "1", "Lemons")]),

    ("Dry Martini", "Martini glass", LOCAL.format("dirty_martini"),
     "https://iba-world.com/dry-martini/",
     ["Put your glass in the freezer.",
      "Add 2 oz gin and 2 tsp dry vermouth to a mixing glass full of ice.",
      "Stir for 30 seconds, until the mixing glass is painfully cold to hold.",
      "Strain into the frozen glass.",
      "Garnish with an olive or a lemon twist if you have one."],
     [bottle("Gin", "2 oz", "gin"),
      bottle("Dry Vermouth", "2 tsp", "vermouth_dry"),
      extra("Olive", "1", "Olives"),
      extra("Lemon twist", "1", "Lemons", "instead of the olive")]),

    ("Bronx", "Coupe", LOCAL.format("bees_knees"),
     "https://imbibemagazine.com/?p=548",
     ["Add 2 oz gin, 1/2 oz dry vermouth, 1/2 oz sweet vermouth, and 1 oz orange juice "
      "to a shaker with ice.",
      "Shake hard until the tin is frosty.",
      "Strain through a fine strainer into a chilled coupe.",
      "Garnish with an orange twist if you have one."],
     [bottle("Gin", "2 oz", "gin"),
      bottle("Dry Vermouth", "1/2 oz", "vermouth_dry"),
      bottle("Sweet Vermouth", "1/2 oz", "vermouth_sweet"),
      mixer("Orange juice", "1 oz", "Orange juice", "fresh"),
      extra("Orange twist", "1", "Oranges")]),

    ("Jasmine", "Coupe", LOCAL.format("hemingway_daiquiri"),
     "https://imbibemagazine.com/?p=525",
     ["Add 1 1/2 oz gin, 3/4 oz lemon juice, 1/4 oz Campari, and 1/4 oz Cointreau "
      "to a shaker with ice.",
      "Shake until cold and strain into a chilled coupe.",
      "Garnish with a lemon twist if you have one."],
     [bottle("Gin", "1 1/2 oz", "gin"),
      mixer("Lemon juice", "3/4 oz", LEMON),
      bottle("Campari", "1/4 oz", "liqueur"),
      bottle("Cointreau", "1/4 oz", "liqueur"),
      extra("Lemon twist", "1", "Lemons")]),

    ("Enzoni", "Rocks glass", LOCAL.format("cardinale"),
     "https://punchdrink.com/recipes/enzoni/",
     ["Drop 5 green grapes into a shaker and crush them with a muddler or the end of a "
      "wooden spoon.",
      "Add 1 oz gin, 1 oz Campari, 3/4 oz lemon juice, and 1/2 oz simple syrup with ice.",
      "Shake hard, then strain through a fine strainer over fresh ice in a rocks glass."],
     [bottle("Gin", "1 oz", "gin"),
      bottle("Campari", "1 oz", "liqueur"),
      mixer("Lemon juice", "3/4 oz", LEMON),
      mixer("Simple syrup", "1/2 oz", "Simple syrup"),
      mixer("Green grapes", "5", "Green grapes", "seedless, muddled")]),

    ("Gin Basil Smash", "Rocks glass", LOCAL.format("southside"),
     "https://iba-world.com/iba-cocktail/gin-basil-smash/",
     ["Put 10 fresh basil leaves in a shaker with 3/4 oz lemon juice and crush them with a "
      "muddler or the end of a wooden spoon.",
      "Add 2 oz gin, 3/4 oz simple syrup, and ice. Shake hard.",
      "Strain through a fine strainer over fresh ice in a rocks glass."],
     [bottle("Gin", "2 oz", "gin"),
      mixer("Lemon juice", "3/4 oz", LEMON),
      mixer("Simple syrup", "3/4 oz", "Simple syrup"),
      mixer("Fresh basil", "10 leaves", "Fresh basil", "muddled")]),
]


def guard_side_files(db_path):
    left = [p for p in (db_path + s for s in ("-journal", "-wal", "-shm")) if os.path.exists(p)]
    if left:
        print("REFUSING TO RUN. SQLite side files present:", *left, sep="\n    ")
        sys.exit(1)


def user_counts():
    import database
    import matching
    database.invalidate_catalog_cache()   # or "after" reads the old catalog
    conn = database.get_db()
    users = [(u["id"], u["username"]) for u in
             conn.execute("SELECT id, username FROM users ORDER BY id").fetchall()]
    conn.close()
    out = []
    for uid, name in users:
        r = matching.get_recommendations(uid)
        out.append((name, r["total_makeable"], r["total_one_away"]))
    return out


def validate(conn):
    """Everything that would import a recipe nobody could ever make, or a page
    with a hole in it."""
    problems = []
    known = {r["name"] for r in conn.execute("SELECT name FROM ingredients").fetchall()}
    known |= {name for name, _cat in NEW_INGREDIENTS}
    lowered = {n.lower(): n for n in known}
    for name, _cat in NEW_INGREDIENTS:
        if lowered[name.lower()] != name:
            problems.append(f"{name!r} exists with different casing: {lowered[name.lower()]!r}")
    seen = set()
    for name, _glass, image, url, steps, rows in RECIPES:
        if name in seen:
            problems.append(f"{name}: listed twice")
        seen.add(name)
        if not (ABOUT.get(name) or {}).get("about"):
            problems.append(f"{name}: no copy in about_text.py")
        if not url.startswith("https://"):
            problems.append(f"{name}: no source_url")
        if image.startswith("/static/") and not (ROOT / image.lstrip("/")).is_file():
            problems.append(f"{name}: stand-in photo missing: {image}")
        if not steps:
            problems.append(f"{name}: no steps")
        for raw, _measure, kind, bottle_type, ingredient, _notes in rows:
            if kind == "bottle_type" and not bottle_type:
                problems.append(f"{name}: {raw} has no bottle_type")
            if kind == "ingredient" and ingredient not in known:
                problems.append(f"{name}: {raw} needs unknown Mixers row {ingredient!r}")
            if kind == "optional" and ingredient and ingredient not in known:
                problems.append(f"{name}: optional {raw} names unknown row {ingredient!r}")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true", help="actually write")
    ap.add_argument("--db", default=DB_PATH, help="SQLite database path")
    ap.add_argument("--postgres", action="store_true", help="target Neon (DATABASE_URL in .env)")
    args = ap.parse_args()

    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    if not args.postgres:
        os.environ["FORCE_SQLITE"] = "1"
    import database

    if args.postgres:
        if not database._is_postgres():
            print("REFUSING TO RUN. --postgres given but DATABASE_URL does not resolve to Postgres.")
            sys.exit(1)
        conn = database.get_db()
        print("Target: LIVE Neon Postgres")
    else:
        guard_side_files(args.db)
        if not os.path.exists(args.db):
            print(f"REFUSING TO RUN. No database at {args.db}")
            sys.exit(1)
        database.DB_PATH = os.path.abspath(args.db)
        conn = sqlite3.connect(args.db)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        print(f"Target: SQLite {args.db}")

    problems = validate(conn)
    if problems:
        print("\nPROBLEMS FOUND. Nothing written:", *problems, sep="\n  - ")
        conn.close()
        sys.exit(1)

    have_ing = {r["name"] for r in conn.execute("SELECT name FROM ingredients").fetchall()}
    have_rec = {r["name"].lower() for r in conn.execute("SELECT name FROM recipes").fetchall()}
    new_ing = [(n, c) for n, c in NEW_INGREDIENTS if n not in have_ing]
    new_rec = [r for r in RECIPES if r[0].lower() not in have_rec]

    print(f"\nMixers rows to add ({len(new_ing)}): " + (", ".join(n for n, _ in new_ing) or "none"))
    print(f"Recipes to add ({len(new_rec)}): " + (", ".join(r[0] for r in new_rec) or "none"))
    skipped = [r[0] for r in RECIPES if r not in new_rec]
    if skipped:
        print(f"Already there ({len(skipped)}): " + ", ".join(skipped))

    if not args.commit:
        conn.close()
        print("\nDRY RUN. Nothing written. Re-run with --commit.")
        return
    if not (new_ing or new_rec):
        conn.close()
        print("\nNothing to do.")
        return

    before = user_counts()
    try:
        for name, category in new_ing:
            conn.execute("INSERT INTO ingredients (name, category) VALUES (?, ?)", (name, category))
        for name, glass, image, _url, steps, rows in new_rec:
            text = "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n" + MARKER
            copy = ABOUT[name]
            conn.execute(
                "INSERT INTO recipes (name, glass, instructions, image_url, source, about, tip) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (name, glass, text, image, SOURCE, copy["about"], copy.get("tip")))
            rid = conn.execute("SELECT id FROM recipes WHERE name = ?", (name,)).fetchone()["id"]
            for order, row in enumerate(rows):
                conn.execute(
                    "INSERT INTO recipe_ingredients (recipe_id, raw_name, raw_measure, "
                    "requirement_type, bottle_type, ingredient_name, notes, sort_order) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (rid, *row, order))
        conn.commit()
    except Exception as exc:
        conn.rollback()
        conn.close()
        print(f"\nFAILED, rolled back, nothing written: {exc}")
        sys.exit(1)
    total = conn.execute("SELECT COUNT(*) AS c FROM recipes").fetchone()["c"]
    conn.close()

    print(f"\nCOMMITTED. {total} recipes in the catalog.")
    print("Makeable / one away, before -> after:")
    for b, a in zip(before, user_counts()):
        print(f"  {b[0]:<12} {b[1]:>3} / {b[2]:<3} -> {a[1]:>3} / {a[2]}")


if __name__ == "__main__":
    main()
