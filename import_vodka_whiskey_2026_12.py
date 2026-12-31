#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vodka and whiskey expansion: 10 recipes, no new Mixers rows (2026-12-30).

    python import_vodka_whiskey_2026_12.py                        # dry run, bomu.db
    python import_vodka_whiskey_2026_12.py --commit               # write bomu.db
    python import_vodka_whiskey_2026_12.py --db copy.db --commit  # write a copy
    python import_vodka_whiskey_2026_12.py --postgres             # dry run, Neon
    python import_vodka_whiskey_2026_12.py --postgres --commit    # write Neon

WHY
---
Aaron asked for more vodka (fresh and herbal, tall and fizzy) and whiskey
(Japanese, Scotch, bourbon or rye), using existing ingredients only. Every
drink here needs ONE bottle, and no name-matched liqueurs.

There is no Japanese whisky type, so the Japanese Highball uses `whiskey`, which
any whiskey fills. The Cablegram and Whiskey Rickey do too, since bourbon and rye
are both traditional.

Mizuwari (whisky and water) was tried and dropped: with no mixer to tick, one
bottle of whisky makes a user 1-ready, which hides their Quick Kitchen Check.
verify_routes.py caught it. Every recipe needs at least one Mixers row.

MEASURES CHANGED FROM THE SOURCE
--------------------------------
  Rich (2:1) syrup became the nearest measure of ordinary simple syrup in the
  Vodka Collins, Caipiroska and Vodka Mojito.
  Vodka Mojito: 2 oz soda, where Difford's adds a 1/2 oz splash. Built tall.
  Vodka Basil Smash and Cablegram: Absolut's 45/20/10 ml scaled to a 2 oz pour.

PHOTOS
------
`image_url` points at a similar drink's photo as a STAND-IN, as in
import_mezcal_gin_2026_12.py. The list to replace is docs/photo-standins.md.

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

NEW_INGREDIENTS = []


def bottle(name, measure, bottle_type, notes=None):
    return (name, measure, "bottle_type", bottle_type, None, notes)


def mixer(name, measure, ingredient, notes=None):
    return (name, measure, "ingredient", None, ingredient, notes)


def extra(name, measure, ingredient=None, notes="garnish"):
    return (name, measure, "optional", None, ingredient, notes)


LIME, LEMON = "Lime juice (fresh)", "Lemon juice (fresh)"
SODA = "Soda water / club soda"
LOCAL = "/static/recipes/{}.webp"
COCKTAILDB = "https://www.thecocktaildb.com/images/media/drink/{}.jpg"

# name, glass, stand-in photo, source_url, steps, ingredients
RECIPES = [
    # ------------------------------ VODKA ---------------------------------
    ("Vodka Collins", "Collins glass", LOCAL.format("juan_collins"),
     "https://www.diffordsguide.com/cocktails/recipe/2050/vodka-collins",
     ["Add 2 oz vodka, 3/4 oz lemon juice, and 3/4 oz simple syrup to a shaker with ice.",
      "Shake until cold, then strain into a Collins glass full of fresh ice.",
      "Top with 3 oz soda water and stir once.",
      "Garnish with a lemon slice if you have one."],
     [bottle("Vodka", "2 oz", "vodka"),
      mixer("Lemon juice", "3/4 oz", LEMON),
      mixer("Simple syrup", "3/4 oz", "Simple syrup"),
      mixer("Soda water", "3 oz, to top", SODA),
      extra("Lemon slice", "1", "Lemons")]),

    ("French 76", "Champagne flute", COCKTAILDB.format("hrxfbl1606773109"),
     "https://www.acouplecooks.com/french-76/",
     ["Add 1 1/2 oz vodka, 3/4 oz lemon juice, and 1/2 oz simple syrup to a shaker with ice.",
      "Shake until cold and strain into a champagne flute.",
      "Top slowly with 3 oz cold Champagne.",
      "Garnish with a lemon twist if you have one."],
     [bottle("Vodka", "1 1/2 oz", "vodka"),
      mixer("Lemon juice", "3/4 oz", LEMON),
      mixer("Simple syrup", "1/2 oz", "Simple syrup"),
      mixer("Champagne", "3 oz, to top", "Champagne", "chilled"),
      extra("Lemon twist", "1", "Lemons")]),

    ("Caipiroska", "Rocks glass", COCKTAILDB.format("jgvn7p1582484435"),
     "https://www.diffordsguide.com/cocktails/recipe/356/caipirovska",
     ["Cut 3/4 of a lime into wedges and crush them in a shaker with a muddler or the end "
      "of a wooden spoon.",
      "Add 2 oz vodka, 3/4 oz simple syrup, and a big scoop of crushed ice. Shake.",
      "Pour everything into a rocks glass, lime and all. Don't strain it."],
     [bottle("Vodka", "2 oz", "vodka"),
      mixer("Lime", "3/4", "Limes", "cut into wedges, muddled"),
      mixer("Simple syrup", "3/4 oz", "Simple syrup")]),

    ("Vodka Basil Smash", "Rocks glass", LOCAL.format("southside"),
     "https://www.absolutdrinks.com/en/drinks/vodka-basil-smash",
     ["Put 15 fresh basil leaves in a shaker with 3/4 oz lemon juice and crush them with a "
      "muddler or the end of a wooden spoon.",
      "Add 2 oz vodka, 1/2 oz simple syrup, and ice. Shake hard.",
      "Strain through a fine strainer over fresh ice in a rocks glass."],
     [bottle("Vodka", "2 oz", "vodka"),
      mixer("Lemon juice", "3/4 oz", LEMON),
      mixer("Simple syrup", "1/2 oz", "Simple syrup"),
      mixer("Fresh basil", "15 leaves", "Fresh basil", "muddled")]),

    ("Vodka Mojito", "Collins glass", COCKTAILDB.format("metwgh1606770327"),
     "https://www.diffordsguide.com/cocktails/recipe/5116/vodka-mojito",
     ["Put 14 fresh mint leaves in a Collins glass with 2 oz vodka, 1/2 oz lime juice, and "
      "1/2 oz simple syrup.",
      "Fill the glass two-thirds with crushed ice and churn it with a long spoon.",
      "Fill to the top with more crushed ice, then pour in 2 oz soda water and stir briefly.",
      "Garnish with a mint sprig if you have one."],
     [bottle("Vodka", "2 oz", "vodka"),
      mixer("Lime juice", "1/2 oz", LIME),
      mixer("Simple syrup", "1/2 oz", "Simple syrup"),
      mixer("Fresh mint", "14 leaves", "Fresh mint"),
      mixer("Soda water", "2 oz, to top", SODA),
      extra("Mint sprig", "1", "Fresh mint")]),

    # ----------------------------- WHISKEY --------------------------------
    ("Japanese Highball", "Highball glass", LOCAL.format("scotch_highball"),
     "https://nikka.com/en/discover/enjoy/",
     ["Fill a highball glass to the brim with ice and add 1 1/2 oz Japanese whisky.",
      "Stir about 10 times to chill the whisky.",
      "Pour 4 1/2 oz very cold soda water slowly down the side, keeping it off the ice.",
      "Lift the ice once with a long spoon, then leave it alone.",
      "Garnish with a lemon twist if you have one."],
     [bottle("Japanese whisky", "1 1/2 oz", "whiskey", "any whiskey works"),
      mixer("Soda water", "4 1/2 oz", SODA, "well chilled"),
      extra("Lemon twist", "1", "Lemons")]),

    ("Cablegram", "Highball glass", LOCAL.format("horses_neck"),
     "https://www.absolutdrinks.com/en/drinks/cablegram",
     ["Add 2 oz whiskey, 3/4 oz lemon juice, and 1/2 oz simple syrup to a shaker with ice.",
      "Shake until cold, then strain into a highball glass full of fresh ice.",
      "Top with 4 oz ginger ale and stir once.",
      "Garnish with a lemon slice if you have one."],
     [bottle("Whiskey", "2 oz", "whiskey", "bourbon or rye"),
      mixer("Lemon juice", "3/4 oz", LEMON),
      mixer("Simple syrup", "1/2 oz", "Simple syrup"),
      mixer("Ginger ale", "4 oz, to top", "Ginger ale"),
      extra("Lemon slice", "1", "Lemons")]),

    ("Presbyterian", "Highball glass", LOCAL.format("horses_neck"),
     "https://www.diffordsguide.com/en-au/cocktails/recipe/3091/presbyterian",
     ["Fill a highball glass with ice.",
      "Pour in 1 1/2 oz Scotch and 1 1/2 oz soda water.",
      "Top with 3 oz ginger ale and stir lightly.",
      "Garnish with a lemon slice if you have one."],
     [bottle("Scotch", "1 1/2 oz", "scotch"),
      mixer("Soda water", "1 1/2 oz", SODA),
      mixer("Ginger ale", "3 oz, to top", "Ginger ale"),
      extra("Lemon slice", "1", "Lemons")]),

    ("Whiskey Rickey", "Highball glass", LOCAL.format("mamie_taylor"),
     "https://cocktailvirgin.blogspot.com/2020/07/joe-rickey.html",
     ["Squeeze half a lime into a highball glass. You want a bit under 3/4 oz lime juice.",
      "Add 2 oz whiskey and fill the glass with ice.",
      "Top with 4 oz soda water and stir once.",
      "Drop in a lime wedge if you have one."],
     [bottle("Whiskey", "2 oz", "whiskey", "bourbon or rye"),
      mixer("Lime juice", "3/4 oz", LIME, "about half a lime"),
      mixer("Soda water", "4 oz, to top", SODA),
      extra("Lime wedge", "1", "Limes")]),

    ("Blinker", "Coupe", LOCAL.format("brown_derby"),
     "https://www.diffordsguide.com/cocktails/recipe/243/blinker",
     ["Add 1 1/2 oz rye, 2 oz grapefruit juice, and 1/2 oz grenadine to a shaker with ice.",
      "Shake until cold and strain through a fine strainer into a chilled coupe.",
      "Garnish with a grapefruit twist if you have one."],
     [bottle("Rye Whiskey", "1 1/2 oz", "rye"),
      mixer("Grapefruit juice", "2 oz", "Grapefruit juice", "pink, freshly squeezed"),
      mixer("Grenadine", "1/2 oz", "Grenadine"),
      extra("Grapefruit twist", "1")]),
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
