# Contributing

Thank you for helping. A bug report, a screenshot of a card that looks wrong or a missing translation is already a contribution.

## Before you start

- A question or an idea: open a [discussion](https://github.com/Simardd77/lnah-ha/discussions).
- A bug or a feature request: open an [issue](https://github.com/Simardd77/lnah-ha/issues/new/choose), the form asks for what is needed.
- A change to the code: open an issue first if it is large, so that we agree on the direction.

## Branches and pull requests

`main` is the only long-lived branch. Work on a branch that starts from it, and come back by pull request. The pull request template lists what to check.

Name the branch after the change: `feat/`, `fix/`, `docs/`, `ci/` or `chore/`. The name only labels the change: a merge publishes only if it raises the version (see below).

## Commit messages

The release notes are built from the commit subjects, so every commit of a pull request appears in them. Start each subject with a prefix, then write the description in English, with no emoji:

```
feat: add a player statistics card
fix: read the standings when a team name has an accent
```

The prefixes are `feat`, `fix`, `docs`, `ci`, `build`, `chore`, `refactor`, `style`, `perf` and `test`. Dependabot uses `ci(deps)` and `build(deps)`. Commits that start with `bump:` are left out of the release notes. A subject without a prefix lands in "Other". Add a body that says what changed and why.

## Setup and tests

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests
```

The tests need only `pytest`: they load the pure parts of the code (`helpers.py`) without Home Assistant. The CI also runs `black --check custom_components tests` and `flake8 custom_components tests --select=E9,F63,F7,F82`.

## Layout

| Path | Content |
|---|---|
| `custom_components/lnah/api.py` | Async client that downloads the two pages |
| `custom_components/lnah/helpers.py` | Pure functions that read the pages (schedule JSON, standings table) and build the views used by the sensors and the cards. This is where most logic and most tests are |
| `custom_components/lnah/coordinator.py` | One coordinator: it wakes up every 15 minutes, reads the site once a day, and every wake-up from 1 hour before to 4 hours after a game. The statistics pages are read when a game has finished, the trades and protected players once a day, and a page that cannot be read keeps its previous content |
| `custom_components/lnah/sensor.py` | Entities |
| `custom_components/lnah/www/` | The cards. `lnah-cards.js` imports `cards/*.js`, which share `lib/base.js` (labels, entity lookup, base class). No build step |
| `custom_components/lnah/brand/` | Logo and icon: `icon.png` (256 px), `logo.png` (192 px wide), their `@2x` versions and `dark_` variants. Home Assistant (2026.3 and later) and HACS read them from there. They come from the league logo and belong to the LNAH |
| `tests/fixtures/` | Trimmed copies of the two pages, used by the tests |
| `docs/images/en/`, `docs/images/fr/` | README screenshots, one folder per language |

## Things to keep in step

- **Version:** bump it in `manifest.json` and in `const.py` (`VERSION`, used in the URL that loads the cards).
- **Translations:** `strings.json` and `translations/en.json` are identical; `translations/fr.json` has the same keys. The card labels are in `STRINGS` in `www/lib/base.js`, with the same keys in `en` and `fr`. The tests check all of this.
- **A new card:** add `www/cards/<name>.js` that calls `define("lnah-<name>-card", ...)`, import it in `www/lnah-cards.js`, add its labels to both languages, and describe it in both READMEs (`README.md` is in French and is the one HACS and the Marketplace display, `README.en.md` is the English one) with a screenshot.

## Continuous integration and releases

`.github/workflows/ci.yml` runs flake8, black, a syntax check of the card files, the tests, the HACS validation and Hassfest.

| Event | Result |
|---|---|
| Pull request to `main` | Validation only |
| Push to `main` (a merge) | Validation, then the stable release `X.Y.Z` if the tag does not exist yet |
| Manual run on `main` (**Actions → CI → Run workflow**) | Same, and fails if the tag already exists |

Only stable releases are published, and a merge publishes a release only when it raises the version. The comments at the top of `ci.yml` explain the rest.

## About the pages

The league has no API, so the code reads two public pages and a layout change breaks it. The reader raises `ParseError` on anything unexpected instead of returning wrong data. Keep it that way, and refresh the files in `tests/fixtures` when the site changes.

- `stats/horaire.html` holds the whole season as a JSON object passed to a script (`{"eventsInfo": ...}`). The keys of `eventsInfo` are UTC timestamps.
- `stats/classement.html` holds the standings table twice (a sticky copy). The first one is read. It is the only source of the team logos and identifiers.
- `stats/classement_joueur.html`, `classement_gardien.html`, `index.html` (the weekly stars), `suspension.html`, `transactions.html`, `joueurs_proteges.html` and `dossier_equipe.html?team=ID` hold plain tables or markup. Their rows are not always closed (`<tr>` without `</tr>`), the standings page never closes its `<caption>`, and the commented-out jersey number cell of the protected list still has its header: `read_tables` and `_align` deal with all three.
- In the team profile, a player who changed teams has a hidden `other_teams` block with the split of the figures: the reader ignores it and keeps the figures of the team of the page.
- Only the address of a player photo is kept (`data-image-src`: the `src` of the team profile is a 700-byte placeholder), and the generic `default_face` picture is dropped. Ages are never read into the views. Do not add them.
- The `robots.txt` of the site excludes the game sheets, box scores and player pages. Never read them, and do not add anything that does.
- Read the site as little as possible (see the refresh policy in `coordinator.py`) and keep the identifying `User-Agent`.

## Trying the cards without Home Assistant

The cards only read `hass.states`, `hass.entities`, `hass.language`, `hass.locale` and `hass.themes`. To try one, serve `custom_components/lnah/www` from a local web server, build a page that passes a fake `hass` object (states taken from real sensor attributes) to the card's `setConfig()` and `hass` setter, and open it in a browser. A card lives in a shadow DOM, so a screenshot tool must run in a real browser.
