# website

The study page and the case inspector, built with Vite and TypeScript and no framework.

- `index.html` holds every sentence of the report. Sentences that carry a claim are copied from `../claims.json` and tagged `data-claim`.
- `src/` draws the data-driven parts: `board.ts` (the two-sided maze), `charts.ts` (the decision ruler and the pair strip), `main.ts` (loading, Retry, the inspector, playback and export), plus the starter's `data.ts`, `prefs.ts`, `playback.ts` and `export.ts`.
- `build/project_data.py` writes `public/data.json` from files covered by the passed validation record and from the pinned maze layouts. It refuses to run if any of them changed.
- `build/check_projection.py` recomputes every field of `dist/data.json` from the raw files, compares every tagged sentence with `claims.json`, checks every number in the built pages against the claims and `claims-allow.txt`, and checks the links.
- `UI-SPEC.md` is the design contract, `palette.json` the declared contrast pairs, `design-entry.json` the registry entry, `qa.config.json` the QA runner's script and `UNSLOP_REVIEW.md` the screenshot review.

## Build and check

```sh
npm ci
npm run build      # writes public/data.json, type-checks, then builds dist/
npm run check      # projection, claims and link check; prints PASS or FAIL
npm run preview    # serves dist/ on 127.0.0.1
```

The data step reads the upstream checkout at `../private/src-clone/mhri_intent` for the maze layouts. On a machine without it, clone https://github.com/vivianchen98/mhri_intent at commit 9e7c90b2a858252f2783096a54b04eb7f837923b into that path first.

## Base path

`vite.config.ts` reads `SITE_BASE` (default `./`). With the default, assets resolve relative to the page, which works for the home page and for a 404 one level below it. A host that serves the 404 page for deeper paths needs `SITE_BASE` set to the absolute base, for example `SITE_BASE=/study/ npm run build`.

## QA

From the toolkit: `cd ../../../toolkit/qa && node qa.mjs <package folder>`. Reports go to `../qa/`; earlier reports move to `../qa/history/`. The case packet the QA run downloads is checked by `python3 tools/check_export.py <packet>` from the package folder. Chart label collisions, words broken inside the word, table columns hidden in a sideways scroll, content past a card's edge, the skip link at large text and band captures of pages taller than 16,000 px come from `node tools/layout_check.mjs` from the package folder (`tools/README.md`), because `qa.config.json` has no setting for them.
