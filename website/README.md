# Website

The study page and case inspector use Vite and TypeScript without a UI framework.

- `index.html` contains the report copy. Claim-bearing sentences match `claims.json` and carry `data-claim` identifiers.
- `src/` draws the two-sided maze, decision ruler and pair strip, and handles saved data, filtering, keyboard navigation, playback and case-packet export.
- `public/data.json` is the checked replay used by the public build. `build/check_projection.py` compares it with the published episodes, cohort, analysis, claim text, structural numbers, maze-wall projections and local links.
- `build/maze-projection-pins.json` records the wall-array hashes from the pinned `mhri_intent` checkout at commit `9e7c90b2a858252f2783096a54b04eb7f837923b`.
- `UI-SPEC.md` records the design contract. `UNSLOP_REVIEW.md` and `UI-REVIEW.md` record visual checks. `COPY_REVIEW.md` covers the text shown in the interface.

## Build and check

```sh
npm ci
npm run build       # checks committed public data, type-checks and builds dist/
npm run check       # checks the public replay, claims, numbers and local links
npm run check:full  # also checks maze output against a pinned upstream checkout
npm run check:layout # browser layout, charts and large-text checks
npm run check:a11y   # axe checks across desktop, tablet, phone and 404 states
npm run preview     # serves dist/ on 127.0.0.1
```

The build reads the committed `public/data.json`; it does not run an experiment or regenerate research results. `build/project_data.py` can regenerate that projection only when the validation record and upstream inputs match their pins. The original research freeze and its inputs remain unchanged.

For `npm run check:full`, clone `https://github.com/vivianchen98/mhri_intent` at commit `9e7c90b2a858252f2783096a54b04eb7f837923b` into `private/src-clone/mhri_intent`. The public build does not require that checkout because the saved replay and wall projections are checked into the repository.

## Base path

`vite.config.ts` reads `SITE_BASE` (default `./`). The repository build uses `/partner-intent-bonus-control/` so assets work on GitHub Pages, including the custom 404 page.

## QA

`../qa/qa-report.json` records the latest browser checks. `../qa/layout-check-summary.json` records the responsive layout run. `../qa/lighthouse/` has local lab results. The latest review covered desktop, tablet, phone, the 404 page, expanded details, keyboard movement, filtering, playback and export. Screenshots are kept with local test evidence rather than committed.
