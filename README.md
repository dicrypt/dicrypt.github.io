# Memento guild profession directory

A static GitHub Pages site for WoW Forever. No API key or paid hosting required. Initial export: Di, Enchanting, 144 recipes.

## Deploy

1. Create a public GitHub repository (e.g. `memento-professions`) with default branch `main`.
2. Extract this ZIP and upload its contents, including the hidden `.github` directory, to the repository root. Using Git locally is recommended.
3. In Settings > Pages, choose GitHub Actions as the source. In Settings > Actions > General, allow read/write workflow permissions if needed. The workflow needs permission to commit the cache to main; branch protection must permit this or the cache step must be removed.
4. Open Actions > Build and deploy directory > Run workflow. The deployment job reports the URL. The first build may take several minutes.

## Update recipes

Replace `data/di/enchanting.md` with the entire new addon export and commit. To add a crafter or profession, add `data/<character>/<profession>.md`, e.g. `data/di/tailoring.md` or `data/another-player/alchemy.md`. The profession comes from the filename and the crafter from the Player header (folder name fallback). Use distinct player names across realms; this initial version does not distinguish identical names. All exports must use Forever Wowhead links. Identical profession, name, type and ID are grouped with multiple crafters. Keep the original exporter format. No frontend edits needed.

## Descriptions

The build script uses TheWoWDB's documented public Forever API (https://thewowdb.com/developers/). It checks exact spell names for enchant IDs even when the export labels them as items, then checks matching item tooltips. Unmatched records remain visibly unavailable rather than showing unrelated data. Item tooltips may include extra item details. Successful results are cached in `data/cache.json`; use the workflow refresh checkbox to re-fetch existing records. Missing records are retried on each build. Source links and attribution are displayed. API availability and actual response payloads have not been live-tested in the creation environment. No descriptions were pre-fetched. The first online build is required to populate them.

For exceptions, edit `data/overrides.json` with verified source data, keyed by original link type and ID, e.g. `{"item:13941":{"description":"Verified effect here","source":"https://www.wowhead.com/forever/spell=13941","kind":"spell","id":13941}}`. Overrides take precedence. Do not use the placeholder as a real effect.

## Local preview

Requires Python 3. Run `python scripts/build.py --offline` to rebuild from exports without network, or `python scripts/build.py` to retrieve descriptions. Then run `python -m http.server 8000 --directory site` and open http://localhost:8000. Do not open index.html directly from disk because browsers may block JSON fetches. No Node dependencies required.

## Files

- `site/`: static frontend and generated recipe JSON
- `data/`: raw Markdown, cache and optional overrides
- `scripts/build.py`: parser and enrichment
- `.github/workflows/pages.yml`: automatic deployment

## Tooltip formatting and cache migration

Every build migrates existing descriptions to the current format without requiring network access. The cache preserves `raw_description` and tracks `format_version`; this version indicates formatting, not a successful fresh lookup. Use `--refresh` or the Actions refresh checkbox to fetch new data. Failed lookups retain existing descriptions. Build logs report refresh, failure, cache and formatting counts. Missing attributes cannot be reconstructed from old cached text. Item HTML is preferred when supplied by the API; only plain text is rendered.
