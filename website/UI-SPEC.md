# UI-SPEC: coordination under incomplete information

Written before any site code, on 1 December 2026. The page is a study report with a working case inspector, built on the toolkit site starter (data loading with Retry, storage-safe preferences, finite playback, provenance export, projection check, 404, footer lines).

## Audience and job

Readers are the paper's authors and people who work on multi-agent planning. In the first screen they should learn the question, the result with its denominator, the control's result and one real saved pair, and they should have one action: inspect a pair. Below that they can pick any of the 405 evaluation pairs, see the maze each player saw, compare the step counts of the three arms on that pair, and download a case packet that `tools/check_export.py` verifies against the raw episode file.

## Direction (Unslop five lines)

- Product: a report and case inspector for one simulation study of IntentMCTS in a two-player maze where each player sees only the walls on their own side of the board.
- Character: exact, candid, a little playful, because the object is a board game.
- World: a printed two-sided game board on a table. Two print inks, one per player, on pale board stock with a faint green-grey tint.
- Moments: the board itself (first screen and inspector) and the decision ruler (the ratio interval against the tie margin). Color lives there; the chrome stays neutral.
- Signature: the two inks. Player one's private walls are always slate blue, player two's are always ochre, and walls both players see are drawn in body ink. The same pairing marks player labels and nothing else.

## Type pairing

- Bricolage Grotesque (variable, OFL, via @fontsource-variable/bricolage-grotesque) for the title and section headings only, weight 500 to 560. Its slightly hand-cut forms suit a board game without turning into a toy.
- IBM Plex Sans (OFL, via @fontsource/ibm-plex-sans) at 400, 500 and 600 for body, controls, tables and figures, with `font-variant-numeric: tabular-nums` on every number.
- Sentence case everywhere, no uppercase tracked labels, no italic emphasis, no negative tracking below 40px.
- Scale (px): 13 meta, 15 small body and controls, 17 body, 20 lead, 28 section title, 36 to 52 page title (fluid with `clamp`).

## Palette with computed contrast

Declared in `palette.json` and checked by `python3 -m prt contrast` (49 pairs, all pass; the lowest are 3.58 for the light control border, which needs 3.0, and 4.71 for the No-Intent mark, which needs 3.0). Three pairs for the selected pair row were added after the first QA pass.

| Role | Light | Dark | Contrast (light, dark) |
|---|---|---|---|
| Page | #f3f4ef | #111412 | |
| Card and board | #fbfbf8 | #181c19 | |
| Raised (selected rows, inputs) | #e8eae3 | #232824 | |
| Body text | #1c201d | #e8ebe6 | 14.92 on page, 15.41 on page |
| Secondary text | #4a524c | #b0b7b1 | 7.3, 9.05 |
| Muted text (meta only) | #5c645e | #959d97 | 5.52, 6.66 |
| Accent (primary action, control arm, key figure) | #1d6b4f | #6cc69c | 5.81 as text on page, 9.0 |
| Player one walls | #285f93 | #86b6e6 | 6.43 on board, 8.08 |
| Player two walls | #8a5c0c | #d8b25e | 5.6 on board, 8.57 |
| No-Intent arm mark | #6b736d | #959d97 | 4.71, 6.19 |
| IntentMCTS arm mark | #343b36 | #cfd5d0 | 11.1, 11.55 |

Blue against ochre stays apart under the common color-vision deficiencies, and the board never relies on hue alone: the view switch shows one player's walls at a time, and shared walls are thicker and drawn in body ink. Hairlines are body text at 12 percent. No gradients, glows or colored shadows.

## Spacing and radius

4px grid. Steps used: 4, 8, 12, 16, 24, 32, 48, 64, 96. Controls 8 to 12 inside, groups 16 to 24 apart, sections 64 to 96 apart. Radius 8 for controls and rows, 12 for cards, 16 for the two large panels, nested radius = outer minus padding. Primary targets are at least 44px tall.

## Layout archetype

Split first screen, then a board inspector. At 1024px and wider the first screen is two columns: left, the title, the question, the result block (ratio, interval, class) and the control's result, with one primary button; right, the saved example board with its three step counts. Below it, in the plan's order: the application (picker beside the board and evidence), the extension experiment (decision ruler, then the 405-pair strip with playback), the paper and what we reproduced, methods and limits, the evidence drawer, and sources and licenses. Below 1024px everything stacks in reading order and the board scales with its viewBox. Content width is capped at 1200px.

## Large text and narrow widths

Added on 1 December 2026, before the code changes that followed the second stage 20 review. The rule: at 390 px with 250 percent text, and at 768 px with 200 percent text, no word breaks inside the word and nothing scrolls sideways.

- Wrapping: `overflow-wrap: break-word`, never `anywhere`. `anywhere` lets a grid or table squeeze a column to one character, which is how the pair facts ended up one letter per line.
- Pair facts: a grid of label-over-value cells, `repeat(auto-fill, minmax(min(100%, 9rem), 1fr))`. That gives four cells in a row on the tablet, two by two on the desktop and the phone, and one column at 250 percent text. The seed label is "Seed (all three arms)".
- Section headings: `min(1.75rem, 16vw)`. At 250 percent on a 390 px phone that is 62 px, still larger than the 42 px body text. Measured on the pass 7 build (fix stage probe, 1 December 2026): the widest word of "The extension experiment" is 340 px and of "The paper and what we reproduced" 348 px, in a 358 px column, and the layout check finds no heading word broken.
- Paths and repository names get a `<wbr>` after each slash, so "check_export.py" and "mhri_intent" move to a new line whole.
- Pair list rows: the pair name above its step counts in every row, so all rows have the same height at default text size.
- The three paper columns reserve two lines for their headings from 900 px up, so the first lines of the three paragraphs align.
- Segmented controls change colour without a transition, so a checked state is complete in the frame after the click.
- Added after reading the old 250 percent capture: the page title is capped at `16vw` like the section headings (at `11vw` it was 43 px, smaller than the 50 px question under it); legend marks sit in a fixed 20 px box centred on the first line of their label; the three arm rows switch together to "name, then bar and value" when their box is under `18rem`; buttons get `0.4em` of vertical padding so large text does not touch their edges.
- Evidence: `tools/layout_check.mjs` checks words in `main` and `footer` at every view and text size, and captures pages over 16,000 px tall in 4,096 px bands. Chrome repeats a single capture past 16,384 px.

Added after the third stage 20 review, before the code changes that followed it:

- Tables: the case table and the ruler table need about 18.5 text widths for four columns. A 390 px phone gives the table box 19 widths at default text size and 7.6 at 250 percent text. Below 18.5 widths each row becomes a block, the row name on its own line and each value beside its column name, so no column hides behind a sideways scroll. The column headers stay in the accessibility tree, visually hidden, and the tables carry explicit table roles, so the block layout keeps the table semantics. The column names shown beside the values are `aria-hidden`.
- Evidence drawer: its summary says what the drawer holds, each claim with its evidence label. The file and field behind each claim are in `claims.json`, which the drawer does not repeat.
- Pair strip slider: it moves under its "Pairs shown" label when the two do not fit on one line. At 250 percent text on the phone the 234 px slider ran past the card's edge (`qa/history/layout-pass-6/phone-text-250-strip.png`).
- Arm bars: the three rows of a pair sit in one grid (`display: contents` on each row), so the bar tracks share one length and the fills share one scale. Separate row grids sized the value column per row, so a shorter value such as "42 steps" gave its bar a longer track. Below 18rem the name takes its own line and the value column is `fit-content(60%)`, which keeps "999 steps" on one line at 250 percent text on the phone.
- Status line: after loading it keeps its box over the example card and is clipped with `clip-path: inset(50%)`, so screen readers still read "Saved results loaded". The 1 px hidden box it used before counted as text squeezed into a narrow column in the toolkit's QA check.
- Heading spacing: below a heading, the gap is `max(16px, 0.57em)` for section headings and `max(8px, 0.4em)` for smaller ones, the same at default size and wider at large text, where a fixed 16 px left a 62 px heading cramped against the next heading.
- Evidence: the layout check fails when a scroll region in `main` is wider inside than its box, when anything in a card runs past the card's padding edge, and when the arm bars of a pair differ in length.

## Signature visualisation

The two-sided maze board, drawn from the three released layouts (mazes 0000, 0001 and 0002, MIT, pinned by sha256). A 9 by 9 grid of cells, the gnome's start, the treasure, and each player's walls in that player's ink. A three-way switch shows "Player one's side", "Player two's side" or "Both sides", which is exactly the incomplete information the paper studies: on either single side, the other player's walls are missing.

Supporting chart, smaller and different in kind: the decision ruler, a horizontal ratio axis with the tie margin as a band, the 95 and 90 percent intervals of the control over IntentMCTS, and the two comparisons with No-Intent as thinner bars. A table alternative sits under it.

Third, the pair strip: 405 marks, one per pair, placed by the log of the control's steps over IntentMCTS's steps. Playback adds the pairs in the sealed play order.

## Data rules

- Every number in page text comes from `claims.json` display values. Claim-bearing sentences are copied verbatim and tagged `data-claim`; `build/check_projection.py` compares each tagged sentence with its claim.
- Values in the inspector and the strip (per-pair steps, switches, success, oracle length, seed, walls) come from `public/data.json`, which `build/project_data.py` writes only from files covered by the passed validation record and the upstream pins. The projection check compares every field back to `results/eval-cohort.json`, `results/extension/run-1/episodes.jsonl`, `results/extension/analysis-run-1.json` and the layout files.
- Structural numbers (maze ids, arm letters, bibliographic ids, the year) are listed in `claims-allow.txt` with a reason.
- Mode label: everything in the application is saved replay of recorded episodes. Nothing is simulated in the browser and nothing is a mock.
- Not shown, because the sealed runner does not log positions: the move-by-move path of an episode. That would need a new run with a position log.

## Control states

- Segmented radio groups (maze, oracle band, outcome) with visible checked and focus states; a search field for a pair number; a pair list as a listbox with one tab stop and arrow-key movement; previous and next buttons; a board view switch; playback buttons and a range input.
- Empty filter result: the list says no pair matches and offers "Clear filters".
- One pair: the list still works with arrow keys.
- Loading: `aria-busy` on the status line and on main. Error: a sentence that says the saved results could not be loaded, with a Retry button. Corrupt or wrong-shape data counts as an error.
- Preferences (board view, filters) are saved to localStorage inside try/catch, and corrupt values fall back to defaults.
- Focus ring: 2px accent outline with 2px offset on every focusable element.

## Motion

- One easing curve, `cubic-bezier(0.22, 1, 0.36, 1)`; 150ms for button hover and press, none on the segmented controls (see "Large text and narrow widths"), 120ms for the strip marks.
- Playback is user-started, finite (405 steps), pausable, resettable and steppable, and it pauses when the tab is hidden. Under reduced motion the Play button is hidden and the strip shows all 405 pairs at once, with the same step controls.
- No entrance animation, no loops, no count-up numbers, no parallax. The page prints as static content with all disclosures open.

## Copy tone

Plain and specific, numbers with denominators, limitations beside the claim they limit. Headlines and labels end without a period. No hype, no exclamation marks, no "for Professor" language. Prose passes /humanizer and the clean-slop scanner.

## Not taken from the /ui skill

The /ui skill's self-contained HTML theme rules (floating toolbar, custom cursor, a looping animated SVG on every page) are for its own single-file pages. Here they conflict with the plan's ban on endless loops and with the research-tool job, and the plan wins.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): the five direction lines, one bright element with quiet chrome, the spacing, radius and easing tokens, and the post-QA signs review recorded in `UNSLOP_REVIEW.md`.
2. W3C ARIA Authoring Practices, listbox and radio group patterns: the pair list keeps one tab stop and moves with the arrow keys, Home and End; filters are native radio groups.
3. web.dev, prefers-reduced-motion: the reduced-motion branch gives the same information as playback (all 405 pairs and the step controls) instead of hiding the chart.
4. MDN SVG: every chart is an inline SVG with `role="img"`, a title and a description, scaled by viewBox, with no label under 12px, plus a table alternative.
5. Lucide icons (ISC): play, pause, reset, step and download icons at 16px, stroke 1.5 (Unslop's token), in the text color of their button.
