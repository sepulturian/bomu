# Bomu

A web app for finding cocktails you can actually make from the bottles you own.
Flask + Neon Postgres (with SQLite local fallback), hosted on Vercel at https://www.bomu.lol. Built for Aaron and his friends.

Current state only. The dated history is in
[`docs/session-log.md`](docs/session-log.md).

---

## Session handoff protocol (Claude Code & Antigravity)

Shared memory between **Claude Code** (auto-loads `CLAUDE.md`) and
**Antigravity** (auto-loads `AGENTS.md` -> `CLAUDE.md`). Neither can see the
other's chats, so anything not written down is lost.

- **At session start:** read `## Where things stand`, `## Running it`,
  `## Gotchas` and `## Recent sessions` before running commands or editing code.
- **At session close ("close sesh" or wrap-up):**
  1. Append a dated `### YYYY-MM-DD` entry (what changed, why, gotchas hit, open
     items / next steps) at the **bottom** of `docs/session-log.md`.
  2. Refresh `## Recent sessions` here to copies of the newest 2 entries.
  3. Update the current-state sections in the present tense. A lesson that will
     still matter next month goes in `## Gotchas` or its section, in a line or two.
- **Keep this file under ~30 KB.** History and narrative go in the log.
- **Never write secret values** (passwords, API keys, full `DATABASE_URL`). Names only.
- **Commit and push `CLAUDE.md` and `docs/session-log.md`** with the session's work.

---

## Where things stand

Live and healthy: 198 recipes, 52 ingredients, 6 users, 44 bottles. Open
signup behind a honeypot field and per-IP rate limits (login 15, signup 8 per
10 min); scans capped at 15 per user per day and 60 shared. Logged-out visitors
can browse `/explore` and `/recipe/<id>`. `check_specs.py`: 0 flags;
`sweep_namematch.py`: 0 BROKEN.

**Counts below were read off live Neon on 2026-12-30** via
`matching.get_recommendations()`, not simulated.

| id | user | bottles | mixers ticked | makeable | one-away |
|---|---|---|---|---|---|
| 1 | aaron | 23 | 22 / 52 | 48 | 85 |
| 2 | Avishka | 0 | 0 | 0 | 0 |
| 3 | Rajapaksha | 0 | 0 | 0 | 0 |
| 4 | lenasheh (Shehan) | 16 | 3 | 0 | 15 |
| 5 | Maho | 1 | 12 | 1 | 18 |
| 6 | Avicci | 4 | 9 | 6 | 52 |

Tonight's empty-bar onboarding and Quick Kitchen Check are aimed at the three
users on 0. **Avicci signed up on 2026-11-22**, the first person through open
signup. The original four friends had added, scanned and rated nothing since
2026-07-24 when last checked (2026-11-21). Visits aren't recorded (#23).
**Read user counts from Neon:** `bomu.db` matches its catalog, not
its per-user tables, and `bomu_live.db` is the frozen 2026-11-15 snapshot.

**Account recovery** (`login_links` on Neon 2026-11-21; see `### Sign-in
links`) is live; no links have been made yet.

**Untracked in the main checkout:** `.claude/` (preview `launch.json`, agent
worktrees) and `redesign/` (the 2026-11-14 brief and mockups) and `static/images/`. Stage files by
name; never `git add -A`.

---

## Running it

- **Live:** https://www.bomu.lol (`https://bomu.lol` 308-redirects to `www`;
  Vercel alias `https://bomu.vercel.app`).
- **Deploys:** Vercel project `sepulturian/bomu`; `vercel.json` routes every
  path to `app.py`. Every push to `main` on
  `https://github.com/sepulturian/bomu.git` deploys to production.
- **Database:** Neon Postgres project `broad-water-80207736` via
  `DATABASE_URL`; local SQLite `bomu.db` when that's unset or `FORCE_SQLITE=1`.
- **Env (names only):** local `.env` (gitignored) holds `DATABASE_URL`,
  `DATABASE_URL_UNPOOLED`, `ANTHROPIC_API_KEY`. Vercel holds `DATABASE_URL`,
  `ANTHROPIC_API_KEY`, `SECRET_KEY`, `SECURE_COOKIES` (Project Settings ->
  Environment Variables; a change needs a Redeploy).
- **`load_dotenv()` searches upward from the calling script's folder**: a
  helper in `%TEMP%` or a scratchpad silently reads SQLite, and anything run in
  a Claude Code worktree (`.claude/worktrees/*`, which has no `bomu.db` or
  `venv`) finds the main checkout's `.env` and reads **live Neon**. Print
  `database._is_postgres()` before trusting a "live" number; run DB checks from
  the main checkout.
- **DNS (Porkbun):** `A @ -> 76.76.21.21`, `CNAME www -> cname.vercel-dns.com`.
- **Legacy host:** `sepulturian.pythonanywhere.com` 301-redirects to
  `www.bomu.lol` (except `/static/`). Free tier: click "Run until 1 month from
  today" on the PA Web tab monthly or the redirect goes dark. Old WSGI file:
  `~/wsgi_before_redirect_2026-11-15.py`.

### Deploy sequence

Production deploys on every push to `main`:

```powershell
cd "C:\Users\sepulturian\Documents\Claude\projects\bomu"
git status -s                  # stage by name; leave .claude/ and redesign/ alone
git add <changed files>
git commit -m "..."
git push origin main           # triggers the Vercel production build
```

Migrations run from the laptop against Neon (the 2026-11 scripts take
`--postgres`) after a dry run and a test on a SQLite copy.

### Sign-in links

No email recovery: from the main checkout (`.env` -> **live Neon**, printed on
line 1):

```powershell
venv\Scripts\python.exe make_login_link.py <username>
```

Prints a 7-day, single-use `https://www.bomu.lol/signin/<token>` (SHA-256 in
`login_links`; revokes older unused links). GET spends nothing; its POST
button signs in to `/account/password` (skips current password for 15 min).
`migrate_login_links_2026_11.py` created the Neon table (2026-11-21); without it
links show the expired page.

### Verification

**Check the matcher, not the browser.** A stale render once cost an hour
chasing a bottle that didn't exist. From the main checkout's root:

```powershell
venv\Scripts\python.exe -c "import dotenv; dotenv.load_dotenv(); import database, matching; print('postgres' if database._is_postgres() else 'SQLITE'); r = matching.get_recommendations(1); print(r['total_makeable'], r['total_one_away'])"
```

In a browser, add a cache-busting query string.

**Render every template before deploying template changes**; `py_compile`
passes templates that 500:

```powershell
venv\Scripts\python.exe verify_routes.py                  # against bomu.db
venv\Scripts\python.exe verify_routes.py --db copy.db     # against a migrated copy
```

It seeds a scratch copy with a user whose shelf exercises the fungible,
sub-typed and name-matched paths, then walks every route, recipe page and POST,
logged out and in. It never touches Neon (`_pg_url()` ignores `DATABASE_URL`
once `DB_PATH` is overridden). For a migration, run it on the current DB (code
must render *without* the new columns, to deploy first) and on a migrated copy.
`init_db()` creates missing SQLite tables on the copy, so a check for "runs
before the migration" must drop the table itself (`check_login_links()` does).

**`check_specs.py`** (read-only on `bomu.db`; `--json`) finds rows, steps and
checklist keys that disagree. Expect 0 flags: anything else is a bug or a gap
in the checker, and a bug found by hand that it missed means it needs a rule.

**`sweep_namematch.py`** (opens `bomu.db` `mode=ro`; `--json`) asks whether
each name-matched row can ever be a substring of a real bottle name. BROKEN is
certain; REVIEW over-flags keys of 3+ words on purpose, so read it; IMPACT
counts per-user *candidates*. Baseline: 0 BROKEN, 6 REVIEW, all known false
positives.

---

## Gotchas

- **This file's claims decay.** Lines here have been false within a day of
  being written. Grep the code before trusting one.
- **`bomu.db` is current** (multi-user, Neon's catalog) since 2026-11-15.
  Docstrings calling it stale (`verify_routes.py`, `migrate_enhancements.py`,
  `sweep_namematch.py`) predate that.
- **SQLite side files can eat committed data** (a `.db-journal` rolled the
  live database back on 2026-07-23). `.gitignore` and every migration script
  refuse to run while `bomu.db-journal`, `-wal` or `-shm` exists; keep that
  guard in new scripts.
- **Verify against the consumer.** Check that an audit or query reads the
  column the code reads (see `### recipe_ingredients`). A shocking number, or
  one suspiciously equal to the snapshot, is evidence about the tool first.
- **Measure real shelves.** "Will this help?" checks read actual `user_stock`;
  assuming every mixer ticked once overestimated 5x.
- **Guard where a value is consumed, not only where it's produced**
  (`_fold()`, `safe_bottle_type()`). The same bug keeps arriving through new doors.
- **Small presentation tasks keep surfacing real bugs.** Take them and look around.
- **Rows differ by backend:** `sqlite3.Row` has no `.get()`; Neon's `_PgRow`
  is a dict. Use `row["col"]` and `"col" in row.keys()`.
- **The catalog is cached** per process for 300 s. On Neon the cache can't see
  data changes, so a catalog migration takes up to 5 minutes to reach warm
  Vercel instances. `get_all_recipes()` returns fresh outer dicts around shared
  inner objects: never mutate `recipe` or `ingredients`.
- **The service worker serves `/static/` cache-first**, so a replaced image
  keeps its old copy until `CACHE_VERSION` in `static/sw.js` is bumped
  (`bomu-v12` now).
- **The live site reads env vars from Vercel, never from `.env`**, and only
  after a Redeploy.
- **A rotated Neon password** shows as `POST /login` 500 (`password
  authentication failed`) while `GET /login` is still 200. Update
  `DATABASE_URL` in Vercel, redeploy, then update `.env`.
- **Chat apps GET every link they preview.** A URL that acts on GET (spends a
  token, writes data) fires before the person taps it: act on POST.
- **Changing a password doesn't sign out other devices:** sessions are signed
  cookies, with nothing server-side to revoke.
- **`app.py` is the repo's one CRLF file.** A Python text-mode rewrite turns
  it LF, a whole-file diff; edit it in place.
- **Vercel rejects request bodies over 4.5 MB** with its own bare 413 page,
  before Flask runs. Any upload path must shrink files in the browser first
  (see Scanner).
- **Templates are cached when debug is off** (`FLASK_DEBUG=0` or a preview
  runner): restart after editing one. `python app.py` runs with debug on.
- **The laptop is Windows PowerShell 5.1:** no `&&`, no `python3` (use
  `venv\Scripts\python.exe`). Say which machine and shell a command is for.
- **Cloud Claude sessions (phone or web) can do the whole deploy** through the
  linked laptop, as of 2026-12-30: migrations run in the laptop's sandbox and
  reach Neon. Git commits and writes to `bomu.db` there need Aaron's delete
  permission for the folder first, or lock and journal files are left behind.
  `git push` has no login there: attach the GitHub repo to the session, carry
  the commits over in a `git bundle`, and push from the clone.
- **Antigravity's default sandbox** blocks `.git`, `npm`/`npx`, network and
  `.env` writes; run those outside it.

---

## Data model

`users`, `bottles`, `ingredients`, `user_stock`, `recipes`, `recipe_ingredients`,
`recipe_enhancements`, `ratings`, `scan_log`, `login_links` (see `### Sign-in
links`). Users: 1 aaron, 2 Avishka,
3 Rajapaksha, 4 lenasheh (Shehan, Aaron's brother), 5 Maho, 6 Avicci.

### recipe_ingredients

Columns `id`, `recipe_id`, `raw_name`, `raw_measure`, `requirement_type`,
`bottle_type`, `ingredient_name`, `notes`, `sort_order`. `requirement_type`:

| value | meaning |
|---|---|
| `bottle_type` | needs a bottle. See matching rules below. |
| `ingredient` | matches the user's Mixers checklist by exact `ingredient_name`. Must already exist in `ingredients` (52 rows) or it can never be satisfied. |
| `optional` | garnishes, rinses, floats. Never blocks makeability. |

**`raw_name` (e.g. `Pimm's No. 1`) and `ingredient_name` (checklist key, NULL on
every `bottle_type` row) are different columns.** Name matching reads
`raw_name` (`_liqueur_satisfied`, `match_recipe`, `missing_ingredient_ids`) with
`notes` as fallback; querying `ingredient_name` on bottle rows yields false
broken counts.

A `bottle_type` row with an empty `bottle_type` is silently skipped by both
functions, so a malformed import row fails open. Validate in the import script.

### recipes

198 rows; `instructions` carries a `[BOMU_REWRITTEN_v1]` marker (stripped by
`clean_instructions`) and holds **numbered steps only**: `instruction_steps()`
numbers every line, so prose there renders as a step (it did, on every recipe,
for three months). Prose goes in `about` (all 198; origin and flavour) or
`tip` (152; "Worth knowing"), from `about_text.py` keyed by recipe name.
`check_specs.py` flags violations under SHAPE. Images: 67 TheCocktailDB
`image_url`s and 117 studio WebPs at `static/recipes/<slug>.webp`;
`recipe_image_url()` prefers the local file. The other 14 borrow another
drink's photo until #26 is done.

**Copy rules** (also in the `about_text.py` and `enhance_text.py` docstrings):

- Nothing invented: documented origin, "contested" where sources disagree,
  flavour only where there is no real history.
- Tips are instructions that change what you do; 46 recipes have none.
- Steps name ingredients exactly as the `recipe_ingredients` rows do.
- Voice (Aaron, 2026-11-20): a bartender with a point of view and dry wit. No
  em or en dashes, no menu fluff (`crisp`, `silky`...), and no opening on a
  publication year unless a story comes with it.
- A rewrite for clarity can add facts: diff meaning against the old copy.

**`recipe_enhancements`** ("Make it your own"): 24 real riffs on 23 recipes.
Copy in `enhance_text.py`, loaded by `migrate_enhancements.py` (`--postgres` for
Neon), which refuses rows with no source, unknown checklist keys or duplicates
of the recipe, and deletes renamed rows. **The matcher never reads it.**
Standard garnishes are `optional` rows in `recipe_ingredients` instead, with
the step saying "if you have one". `source` shows as a tag, "By the book" or
"Bartender's habit".

### ingredients

Checklist labels are **shopping instructions**: the spotlight and Quick Kitchen
Check tell people to go buy them (hence `Grape Soda` -> `Grapefruit soda`,
`Coconut cream` -> `Cream of coconut`). Sentence case, printed as stored. The
checklist is non-alcoholic except `Champagne`, `Prosecco`, `Red wine` and
`White wine`; liqueurs are never checklist rows (they're name-matched bottles,
so Campari can't stand in for Cointreau).

A rename touches the `ingredients` row, `recipe_ingredients` rows
(`ingredient` and `optional`), `recipe_enhancements` rows, `user_stock` ticks
(if merging or clearing), `SEED_INGREDIENTS` in `database.py` and
`SUGGESTIONS` in `suggestions.py`. There are no ingredient photos any more.

A `user_stock` row is a tick. `/stock-add` and `/quick-setup` call
`add_ingredients_to_stock()`, which only adds. The Mixers page autosaves one
tick per request through `POST /checklist/item` (`set_ingredient_stock()`),
answers JSON with the real count, and puts the box back with an error if the
save fails. `set_all_ingredients_stock()` wipes the user's checklist first and
is only for the no-JavaScript `/checklist` submit: never send a whole page's
checklist from code that can run on a stale page (it used to, and unticked
items added elsewhere). Signed-out requests sent with
`X-Requested-With: fetch` get a 401 JSON answer, not a login redirect.

---

## The matcher (`matching.py`)

**Fungible spirits** match by category via `FUNGIBLE_TYPES`; generic parents
accept their sub-types (`whiskey` accepts bourbon/scotch/rye/irish).

**Name-matched** types (`liqueur`, `amaro`, `other`, plus `SPECIALTY_KEYWORDS`
such as cachaca and pisco) match by substring against the bottle's name and
brand, so Campari never satisfies Cointreau. Keys come from
`_liqueur_keys(raw_name, notes)`: whole strings only (the accent-folded source,
plus one copy with brackets and `liqueur|liquor|the` stripped on word
boundaries), and a key needs 4+ characters. A row that reads like a sentence
(`Elderflower Liqueur (St-Germain)`) can never match, and `Cointreau (orange
liqueur)` yields `cointreau orange`, which no bottle contains: keep notes
short. Matching is accent-insensitive (`_fold()` on both sides).

When adding a name-matched row, check accents (`check_specs.py` still flags
them) and **brand names where a category belongs**: the Sazerac once required
`Ricard` while four anise drinks wanted `Absinthe`. `check_specs.py` knows the
anise and cherry-liqueur families; add new ones to `FAMILIES`.

### Sub-types (added 2026-07-24)

`rye`, `irish`, `vermouth_sweet`, `vermouth_dry`. Generic legacy bottles stay
**permissive** (`rye` accepts `{rye, whiskey}`, `vermouth_sweet` accepts
`{vermouth_sweet, vermouth}`), because hiding a drink someone can make is worse
than mild permissiveness. `bourbon` and `scotch` stay strict: the scanner
identifies them reliably. The Sazerac is on `rye` on purpose.

### Distinct-bottle assignment

Each deduplicated slot needs a *different* bottle (bipartite matching in
`_assign_distinct_bottles`), so one Laphroaig can't fill both halves of
Cameron's Kick. Identical requirements dedupe first, on purpose: Penicillin's
blended Scotch and Islay float are one `scotch` slot.

**Four places implement this and must change together:** `match_recipe`,
`missing_ingredient_ids` (or the recipe page highlights different rows than the
lists used), `build_onboarding_data()`, and the onboarding JS in
`tonight.html` (`canFillSlots`).

### The one-ingredient spotlight (replaced mixer gap, 2026-11-15)

`build_one_away_spotlight()` picks the ONE mixer or bottle unlocking the most
drinks for Tonight's card.

- Mixers get a 1-drink head start; the 2-drink floor applies **before** ranking
  (after, it hid Shehan's card). Rotates daily across top 4; unchecklistable
  mixers are skipped.
- Headline drink: liked first, avoids disliked, then lowest recipe id.
- "I have this" POSTs `/stock-add`; "Add to my bar" links to
  `/bar?sheet=add&type=…` (`&name=…` if name-matched; `/bar` checks
  `VALID_BOTTLE_TYPES`). `/one-away` and recipe pages share these buttons.
- Copy: `SPOTLIGHT_LINES` in `app.py`, `(text, is_drink)` segments (no `|safe`).

Also on Tonight: 0-ready users with bottles get Quick Kitchen Check
(`build_kitchen_check()`: <=10 non-wine mixers), empty bars get 2-step
onboarding, and `pick_featured_pour()` rotates daily without back-to-back
repeats.

**Never key a template dict with a dict-method name** (`items`, `keys`,
`values`, `get`): Jinja resolves `gap.items` to `dict.items()` and the page 500s
at render, which `py_compile` can't see.

---

## Scanner

One page, `/scan` (`/scan-bulk` is an alias): 1 to 6 photos (`SCAN_MAX_PHOTOS`),
each of one bottle or many. `scan_photos()` sends them in **one** Claude call
(`claude-sonnet-4-6`) so a bottle in two shots is listed once, and the answer
goes to `confirm_bulk.html`. `SCANNER_CLASSIFICATION_RULES`: RTDs, seltzers,
beer and wine go to `other` (a Vodka Cruiser tagged `vodka` once offered an
alcopop Martini), sub-types only when the label is clear. The prompt lists the
types itself, so a new type means `BOTTLE_TYPE_CHOICES`, the prompt, and
`FUNGIBLE_TYPES` if fungible.

**Each photo counts as one scan** against the caps (`log_scan()`) once Claude
answers, identified or not, because it was billed; a scan that raises doesn't
count. Replies go through `_parse_scan_json()`, which never raises.

**Errors carry a code** (`scan_failure_message()`): 401 is a dead API key,
`credit` an empty balance, 429 or 5xx is worth retrying. Vercel's free plan
keeps logs for one hour, so the code in a screenshot is often all there is.
`flash(msg, "sticky")` stays up; ordinary flashes fade after 4 s.

**Photos are shrunk in the browser** (`components/photo_upload.html`, 1568 px
JPEG to match `prepare_image()`, tighter if the batch is over 3.9 MB) because
Vercel refuses uploads over 4.5 MB. `MAX_CONTENT_LENGTH` is 4 MB, so anything
that skips the shrink (no JavaScript) gets the app's own message.
`verify_routes.py` `check_scanner()` covers the server side with a fake Claude
client; the picker needs a real browser click to test.

`BOTTLE_TYPE_CHOICES` (`app.py`) feeds every bottle-type `<select>` (four
templates); add types there. Raw types shown to users go through the
`type_label` filter, and a display filter isn't done until every render site
is converted.

### Untrusted type values

`safe_bottle_type()` coerces anything not in `BOTTLE_TYPE_CHOICES` to `other`
on every write path (`/add`, `/edit`, `/confirm-bulk`); `other` is
name-matched, so it never fungibly satisfies a category. Any new `<select>` of
types needs a blank option AND that coercion: without the blank, an unreadable
scan defaulted to **Gin** and the app offered Martinis.

---

## Adding recipes

Standalone, reviewable, idempotent scripts (template:
`import_whiskey_expansion.py`): dry run by default, `--commit` to write;
validate every row against the live `ingredients` table first; one transaction,
rolled back on error; match on name so a re-run is a no-op; journal/WAL guard.
Check each spec against a named source (Difford's, IBA, Imbibe, PUNCH) and
record the URL.

**Every recipe needs at least one Mixers row.** Whisky and water (Mizuwari)
made anyone with one whisky bottle 1-ready, which hides Quick Kitchen Check.

Prefer existing ingredients: a new checklist row starts **unticked for every
existing user**, so its recipes stay invisible until people update their
Mixers. Justify each one in the script's docstring. Prefer recipes needing ONE
fungible spirit; drinks needing two or three name-matched liqueurs only
inflate one-away (77 deep for Aaron). Catalog size isn't the constraint:
125 -> 171 recipes bought Aaron 5 drinks when three mixer ticks would have
bought 14.

**Split migrations by expected matcher effect.** Copy and enhancement
migrations must move every user's counts by zero (`migrate_copy_2026_11.py`
asserts it); spec fixes may move them. Kept apart, each number checks its own
script.

---

## Templates

`base.html` holds the design system in one `<style>` block ("Nocturnal Speakeasy
Utility": `--bg-base` `#0b0907`, `--zest` `#dfb049`, `--sage` `#6e9f77` for
Ready/Stocked, `--terracotta` `#d46b50`, Barlow Condensed display, Plus Jakarta
Sans UI/tabular numerals). Page styling is inline; shared rules belong in
`base.html`. Drink lists use `cocktail_specimen` glassware SVGs (10 vessels, 14
tones/gradients, and data-driven micro-garnishes via cached `_recipe_meta_map()`,
backed by shared `<defs>` gradients in `base.html`); full-bleed photos sit on
Tonight's Featured Pour, One Away carousel, Recipe headers, and Onboarding. Bottom
bars are solid `#120e0b`; Recipe includes a `1× | 2×` scaler.

**Buttons ("the pour")** are documented above `.btn` in `base.html`. `.btn` is
the ONE main action per view (solid zest, liquid fill on hover/press,
`.is-pouring` on tap; disabled primary `.btn` uses Dormant Brass Glass until
valid); `.btn-glass` pours full on press and needs `data-label` matching its
text; `.btn-secondary`, `.btn-ghost` and `.btn-danger` are quiet. `.btn` is
`white-space: nowrap`, so long labels overflow. No offset shadows, all-caps,
serif buttons, gradients, glows or 999px button radii ("an AI giveaway"); chips
and status pills stay rounded.

- **Words:** "Ready" means makeable, "One away" means one ingredient short.
  Tonight's stat line says "almost there" so no word-number follows a digit.
- **No `|safe` anywhere; keep it that way.** It once let a bottle named
  `<img src=x onerror=...>` run (self-XSS). Type `·`, not `&middot;`.
- **No `|title` on names:** it prints `Peychaud'S Bitters`.
- New ingredients render twice on the Mixers checklist (new group plus their
  category); JS in `my_bar.html` keeps each pair in sync.
- Safari draws its own `<summary>` marker: custom-layout summaries use
  `.bare`; the rest keep the triangle as the "this opens" cue.

---

## Backlog

*(Existing IDs preserved so references in earlier session logs stay readable.)*

5. **Rum and sherry sub-types.** Light vs aged vs Jamaican rum are not
   interchangeable, and `sherry` has no type at all: Adonis, Bamboo, and Sherry
   Cobbler sit on `other` and match by the word "sherry", so fino, amontillado,
   and cream sherry are interchangeable to the matcher. Adonis specifically says
   cream sherry will ruin it. *(Old `#12` merged in; "gin / sloe gin" removed
   2026-11-20 because 0 catalog recipes use sloe/Old Tom/Plymouth/Genever and
   scanner prompts already enforce full-strength ~30%+ ABV.)*
17. **Delete the leaked connection string and rotate the Neon password.** The
    Antigravity log `~\.gemini\antigravity\brain\179a4452-...\browser_sandbox\outputs\step_88.json`
    still exists (checked 2026-11-15) and holds the `DATABASE_URL` extracted
    during recovery. Delete it, then reset the `neondb_owner` password in the
    Neon console and update `DATABASE_URL` in Vercel (redeploy) and in local
    `.env` (`DATABASE_URL`, `DATABASE_URL_UNPOOLED`). Aaron's action.
22. **Audit Neon's other tables for constraints `migrate_to_postgres.py` lost.**
    Raised 2026-11-15; only `recipe_enhancements` was checked and fixed to match
    SQLite (2026-11-19). Compare every table's constraints and indexes with
    `database.init_db()`.
23. **Record when users last open the app.** Only writes are recorded, so
    there's no telling whether friends use Bomu. `last_seen_at` on `users`,
    written at most once a day per user by a fail-safe `before_request` hook
    (code may deploy before the Neon migration), plus a read-only report script.
24. **Check before deploying.** Every push to `main` goes to production
    unchecked; `verify_routes.py` takes ~3 s. A tracked pre-push hook
    (`core.hooksPath`) or a GitHub Action.
25. **Small findings from the 2026-11-21 review.** "Surprise me", "Add to my bar"
    and "out" are 36-40 px tall; TheCocktailDB images load at 700 px for ~150 px
    tiles; a scanned Prosecco or wine bottle is an `other` bottle and never
    satisfies the Prosecco/Champagne/wine checklist rows (affects no one today);
    login and signup rate limits live in process memory, so they're per Vercel
    instance.
26. **Next Antigravity session: generate remaining 14 recipe photos.**
    13 of the original 27 from `import_mezcal_gin_2026_12.py` and
    `import_vodka_whiskey_2026_12.py` were generated and deployed on
    2026-12-30; the remaining 14 still show stand-ins. File names, what each
    should show and the house style are in
    [`docs/photo-standins.md`](docs/photo-standins.md). Saving
    `static/recipes/<slug>.webp` is enough; no database change.

---

## Recent sessions

Copies of the newest 2 entries; every entry, oldest first, is in
[`docs/session-log.md`](docs/session-log.md).

### 2026-12-30 (second session) — 10 vodka and whiskey recipes (Claude)

**Catalog 188 -> 198** (`import_vodka_whiskey_2026_12.py`, run on `bomu.db` and Neon). Vodka: Vodka Collins, French 76, Caipiroska, Vodka Basil Smash, Vodka Mojito. Whiskey: Japanese Highball, Cablegram, Presbyterian, Whiskey Rickey, Blinker. Aaron asked for fresh or fizzy vodka drinks and Japanese, Scotch, bourbon or rye ones, existing ingredients only: one bottle each, no new Mixers rows. Copy in `about_text.py`; source URLs and changed measures are in the script. Aaron went from 44 to 48 makeable on live.

**Photos:** all 10 use stand-ins and were added to `docs/photo-standins.md` (17 -> 27).

**Verified:** `verify_routes.py` 0 failures, `check_specs.py` 0 flags across 198, `sweep_namematch.py` 0 BROKEN, 198 on live `/explore` after the deploy.

**Gotchas hit:** Mizuwari (whisky and water) was on the first list and `verify_routes.py` failed on it: with no mixer to tick, one whisky bottle makes a user 1-ready and hides Quick Kitchen Check, which would have hit Shehan. Cablegram replaced it. The old note that Claude can't commit or push was out of date; see Gotchas.

**Open / next:** Antigravity: #26, the 27 photos. Not yet tried on live: several photos in one scan. Aaron: #17 Neon password. Then #23 (last-seen) and sign-in links for friends.

### 2026-12-30 (third session) — 13 recipe photos + recipe dock Home button & mobile UX polish (Antigravity)

**Multi-photo scan confirmed working on live** by Aaron earlier today.

**Recipe photos (104 -> 117 studio WebPs, commit `3b44f3a`):** Generated and deployed 13 of the 27 missing December 2026 recipe photos at `480×480` WebP (13.6–24.8 KB each) after a 3-drink style check (`naked_and_famous`, `mezcal_margarita`, `japanese_highball`), followed by `mezcal_paloma`, `mezcal_mule`, `medicina_latina`, `maximilian_affair`, `single_village_fix`, `division_bell`, `mezcal_last_word`, `gin_fizz`, `gin_it`, and `bronx`. Hit image-generation quota (`HTTP 429 RESOURCE_EXHAUSTED`, ~5 h reset) partway through Batch 2; updated `docs/photo-standins.md` and Backlog #26 to the 14 remaining.

**Recipe dock Home button & mobile UX polish (commit `122fe69`):** Aaron flagged no Home navigation on `/recipe/<id>` (which hides both topbar and 4-tab bar). Added a `home` icon (`templates/components/icons.html`) paired with `< Back` in a single shared-border `.dock-nav-group` (`templates/recipe.html`) when logged in, plus all 7 findings from a `pro` mobile UX review: omitted duplicate `.dock-home` and shortened `Match my bar` -> `Sign up` when logged out (with matching `44px` Plus Jakarta Sans dock controls and `<=430px` Back-label collapse); bumped dock and `#reset-pours` tap targets to `44px` and fixed `box-sizing` safe-area clipping on `.bartender-dock` and `.tabbar` (`templates/base.html`); raised mobile hero height (`244px`, `object-position: center 20%`, lighter upper scrim, `-52px` title overlap) so tall rims/garnishes aren't cropped; tightened `< Back` origin + self-loop guard after POST-redirects; moved `+1 more bottle(s)` out of `<button class="pour-row">` into a sibling zest button with `aria-expanded`; replaced whole-row `opacity: 0.86` on optional rows with `.is-optional` text dimming and drew `.is-missing`'s terracotta bar via `::before` to keep checkboxes aligned; added `:focus-visible` outlines, replaced hardcoded `#0b0907`/`#15110d` with CSS tokens, and replaced `&middot;` with `·`. Updated `verify_routes.py` logged-out CTA assertion (`Sign up`).

**Verified:** `verify_routes.py` 0 failures (`198 ok, 0 failed`), `check_specs.py` 0 flags across 198, mobile browser check at `390×844` and `360×844` (zero horizontal overflow, clean hero framing), and Aaron verified the logged-in dock on a local SQLite preview.

**Gotchas hit:** Image-generation quota capped at ~13–14 generations per ~5 h window (`gin_fizz.webp` also has a slightly thicker foam cap if Aaron wants a redo later). `verify_routes.py` asserts exact logged-out CTA text on `/recipe/1` (`Match my bar` -> `Sign up`). Generating a local preview login link touches `bomu.db` — never stage `bomu.db`.

**Open / next:** Antigravity: finish remaining 14 photos in `docs/photo-standins.md` (#26) once image quota resets (and optionally redo `gin_fizz.webp`). Aaron: #17 Neon password. Then #23 (last-seen) and sign-in links for friends.
