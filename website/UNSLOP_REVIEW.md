# Unslop review of the QA screenshots

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), `references/signs.md`, applied to the screenshots of the first QA pass. I opened `desktop-home.png`, `phone-home.png` and `desktop-dark.png` as images, cut into viewport-sized pieces, and went through every group in signs.md. The audit read as light slop, so this was a polish pass: the direction, palette, type and layout in `UI-SPEC.md` stayed.

- Before: `qa/history/screenshots-pass-1/` (first QA pass, 1 December 2026; its report is the oldest file in `qa/history/`).
- After: `qa/screenshots/` from the final QA pass. File names are the same in both folders.

## Signs found and fixes

| # | Sign (signs.md group) | Where | Fix | Before, after |
|---|---|---|---|---|
| 1 | Cramped space above a section next to big gaps elsewhere (Spacing) | `.wrap { padding: 0 24px }` reset the vertical padding of every section that also had `.wrap`. "The extension experiment" and "Methods and limits" sat about 16px under the band above, while other sections had 64px. On a phone the kicker touched the masthead rule. | `.wrap` now sets only left and right padding, at both breakpoints. | `desktop-home.png`, `phone-home.png` |
| 2 | A group closer to its neighbour than to its own items (Spacing) | Methods and limits used CSS columns, so the note that limits claim C11 (separate context, not independent replication) broke to the top of the second column, away from the claim. | Each claim and its note form one grid item, so a limitation always sits under the claim it limits. | `desktop-home.png`, `desktop-expanded.png` |
| 3 | Things that do not line up (Spacing) | The footer rule ran 24px past the text column on both sides, while the drawer rules above it align with the text. | The rule is drawn inside the content box. | `desktop-home.png` |
| 4 | Navigation that does not collapse on small screens (Landing pages and heroes, Layout pass) | At 390px the four links wrapped to two rows, with "Evidence" alone on the second. | Shorter labels (Pairs, Experiment, Paper, Evidence) fit one row at 390px. | `phone-home.png` |
| 5 | Chart labels that float away from the chart (Components) | The ruler's "Equal steps" label sat about 30px under the plot, and the 1.00 line had no value although the caption cites 1.00. | The label sits on the axis and reads "Equal steps, 1.00". | `desktop-home.png` |
| 6 | A chart that reads as noise (Components) | The end columns of the pair strip hold every pair beyond an eighth or eight times, clamped, and looked like data spikes. | End labels "an eighth or less" and "eight times or more". | `desktop-home.png` |
| 7 | Muted text below contrast on a selected state (Surfaces and color) | Dark theme: muted meta text on the selected pair row measured 4.37 to 1 (axe `desktop-dark` and Lighthouse). | Selected rows use the secondary text role: 5.94 to 1 dark and 6.32 to 1 light, both declared in `palette.json`. | `desktop-dark.png`, `step-keyboard-moves-in-the-pair-list.png` |

Fixed in the same passes because QA flagged them, not because of a sign: horizontal overflow at 250 percent text on a phone (the first-screen text column, the arm rows and the playback state line; `phone-text-250.png`), two steps whose checks treated SVG lines as invisible (the checks now read the board title and legend), and a layout shift on desktop when the example board appeared (space is now reserved; Lighthouse desktop CLS went from 0.115 to under 0.01).

## After the stage 20 verification

The stage 20 verifier read the pass 5 screenshots, now kept in `qa/history/screenshots-pass-5/`, and found four layout defects that QA pass 5 (49 of 49) did not catch. The fix stage added `tools/layout_check.mjs` to catch them. Its first run, on the unchanged build, failed 10 of its 24 checks (the report is the oldest `layout-check-*.json` in `qa/history/`) and also found a fifth collision on the tablet ruler.

| # | Problem | Where | Fix | Before, after |
|---|---|---|---|---|
| 8 | Chart labels on top of each other or on a line | Phone ruler: "0.931" over the end of "Control over IntentMCTS", and "1.024" on the equal-steps line. Tablet ruler: "0.848" over the next row's "0.877". | On a narrow ruler the row label sits 32px above its row with a halo in the card colour. On every width the interval ends sit beside the caps. | `phone-home.png`, `tablet-home.png`; `qa/layout/phone-ruler.png`, `qa/layout/tablet-ruler.png` |
| 9 | Axis labels on top of each other | Pair strip at 768px: "an eighth or less" with "a quarter", and "four times" with "eight times or more". | From 560 to 999px the two end labels take their own row under the tick labels. | `tablet-expanded.png`; `qa/layout/tablet-strip.png` |
| 10 | Words broken inside the word | Phone tables: "Step / s", "Switche / s", "IntentMCT / S", "reporte / d here". | `th` and `td` no longer take `overflow-wrap: anywhere`, which let the table squeeze columns below one word. Their scroll regions take any overflow. | `phone-expanded.png`; `qa/layout/phone-case-table.png`, `qa/layout/phone-ruler-table.png` |
| 11 | Skip link visible without focus at large text | `top: -64px` was less than the link's height at 200 and 250 percent text; at 250 percent it covered half the masthead name. | A transform moves the link up by its own height plus 16px, so it stays hidden at any text size until it has focus. | `tablet-text-200.png`, `phone-text-250.png`, `phone-404-250.png`; `qa/layout/*-top.png` |

After the fixes the layout check passed 24 of 24 and QA pass 6 passed 49 of 49. The before screenshots are in `qa/history/screenshots-pass-5/` and the after screenshots in `qa/screenshots/`, with the same file names.

## After the second stage 20 verification

Signs found on the QA pass 6 screenshots, now kept in `qa/history/screenshots-pass-6/` (the layout crops in `qa/history/layout-pass-6/`). Items 12 and 13 are the verifier's; the rest come from my review of the desktop page cut into 1,800 px slices and of the first 16,384 px of `phone-text-250.png` cut into side-by-side strips. Below that height the pass 6 capture repeats itself, so nothing further down the 250 percent page could be reviewed from it.

| # | Sign (signs.md group, or the stage 20 report) | Where | Fix in the source | Before |
|---|---|---|---|---|
| 12 | Words broken inside the word (stage 20) | 250 percent text, phone: the pair facts one character per line, "experiment" and "reproduced" in two section headings, "check_export.py" in a code span, "mhri_intent" in a link | `overflow-wrap: break-word` everywhere instead of `anywhere`; the facts become label-over-value cells in an auto-fill grid; section headings capped at `16vw`; a `<wbr>` after each slash in the path and the repository name | `phone-text-250.png` |
| 13 | Rows in one list with different heights (Spacing) | Phone pair list: a row whose step counts fit beside the pair name stays on one line, the others take two | The pair name sits above its step counts in every row | `phone-home.png` |
| 14 | Too many sizes, hierarchy inverted (Type) | 250 percent text, phone: the page title (capped at `11vw`, 43 px by its CSS) is smaller than the question under it (50 px) | The title cap is `16vw`, the same as the section headings | `phone-text-250.png` |
| 15 | Icons nudged off the column (Icons) | 250 percent text, phone: legend marks of different widths start the labels at different x positions, and a wrapped label puts its mark between its two lines | A fixed 20 px mark box centred on the first line of each label | `phone-text-250.png` |
| 16 | Rows in one list with different structure (Spacing) | 250 percent text, phone: the No-Intent row keeps "42 steps" beside its bar, while the IntentMCTS and control values drop under their bars | The three rows switch together to "name, then bar and value" when their box is narrower than `18rem` | `phone-text-250.png` |
| 17 | Text touching its control's edges (Details) | 250 percent text, phone: "Inspect a pair" fills its 44 px button from top to bottom | Buttons get `0.4em` of vertical padding | `phone-text-250.png` |
| 18 | A state caught mid-change (Motion) | The segmented controls fade their background over 150 ms, so `step-filter-longest-band.png` shows "All" still filled after "13 or more" was picked | The segmented controls change colour at once | `step-filter-longest-band.png` |
| 19 | Things that do not line up (Spacing) | Desktop: in "The paper and what we reproduced" the third heading takes two lines, so its first paragraph starts one line lower than the other two | The three headings reserve two lines from 900 px up | `desktop-home.png` |
| 20 | Icons in more than one stroke (Icons), left as is last time | Icon stroke 2 against Unslop's 1.5 token | Stroke 1.5 | `desktop-home.png` |
| 21 | Two hairlines 64 px apart (Spacing), left as is last time | The last drawer's bottom rule and the footer rule | The last drawer has no bottom rule; the footer rule closes the page | `desktop-expanded.png` |

Status: built on 1 December 2026 as pass 7 (06:43 IST), in the fix stage after the third stage 20. After screenshots for items 12 to 21, with the measured values from a private probe of the built page (`private/fix-stage-2/probe-2/probe.json`):

- 12: the pair facts sit one per row with every value on one line at 250 percent text (`qa/layout/phone-text-250-facts.png`); the widest heading words are 340 and 348 px in the 358 px column; the layout check finds no word broken inside the word at any of its 5 views or on the 404 page.
- 13: every pair list row is 62 px tall at default size on all three widths (`phone-home.png`).
- 14: the page title is 62.4 px and the question under it 50 px at 250 percent text (`qa/layout/bands/phone-text-250-01.png`).
- 15: the legend marks start every label in one column (`qa/layout/bands/phone-text-250-02.png`).
- 16: replaced by item 25 below, which moves the three rows into one grid.
- 17: button text sits 10 to 12 px from the button's top and bottom edges at 250 percent text and 8 to 9 px at 200 percent (`phone-404-250.png`, `tablet-text-200.png`).
- 18: `step-filter-longest-band.png` shows "13 or more" filled and "All" clear in the same frame.
- 19 and 20: `desktop-home.png`, the three paper paragraphs start on one line and the icons draw at stroke 1.5.
- 21: `desktop-expanded.png`, one rule above the footer and none under the last drawer.

## After the third stage 20 verification

The third stage 20 found `website/dist/` still at pass 6, the two four-column tables cut off at the card edge at 250 percent text (its item 2) and an evidence drawer summary that promised source files the drawer did not show (its item 7). I read the pass 7 build, the QA screenshots and the band captures, cut into side-by-side strips, against `references/signs.md`, and found items 24 to 26 there. The before files for items 22 and 24 are pass 6 layout crops in `qa/history/layout-pass-6/`; items 25 and 26 were seen on the first pass 7 build, whose review sheets are kept privately in `private/fix-stage-2/sheets-1/`.

| # | Sign (signs.md group, or the stage 20 report) | Where | Fix | Before, after |
|---|---|---|---|---|
| 22 | Columns hidden behind a sideways scroll (stage 20) | 250 percent text, phone: the case table showed Arm and Steps and hid Switches and "Reached the treasure"; the ruler table hid both interval columns | Below 18.5 text widths each row becomes a block, its name on one line and each value beside its column name; explicit table roles keep the table semantics | `phone-text-250-case-table.png` and `phone-text-250-ruler-table.png` in `qa/history/layout-pass-6/`, then in `qa/layout/` |
| 23 | A label that promises what the page does not show (stage 20) | The evidence drawer summary said "with its label and source files"; the drawer lists each claim's id, label and sentence | The summary reads "Evidence drawer: every claim on this page, with its evidence label" | `step-open-the-evidence-drawer.png` in `qa/history/screenshots-pass-6/`, then in `qa/screenshots/` |
| 24 | Content past its container's edge (Spacing) | 250 percent text, phone: the 234 px "Pairs shown" slider ran past the strip card's right edge | The slider moves under its label when the two do not fit on one line | `phone-text-250-strip.png` in `qa/history/layout-pass-6/`, then in `qa/layout/` |
| 25 | Marks of one chart on different scales (Components), and rows of different structure (Spacing) | Every width: each arm row was its own grid sized to its own value, so "42 steps" gave No-Intent a longer bar track than "122 steps" gave IntentMCTS. At 250 percent text "122 steps" and "114 steps" broke onto two lines and "42 steps" did not | One grid for the three rows, so the tracks share one length; at large text the value column keeps "999 steps" on one line | `phone-text-250-bands-sheet01.png` in `private/fix-stage-2/sheets-1/`, then `qa/layout/*-example-bars.png` and `*-case-bars.png` |
| 26 | Cramped space next to big type (Spacing) | 250 percent text: a fixed 16 px under the 62 px "The paper and what we reproduced", then the 50 px first column heading | Gaps under headings grow with the heading: `max(16px, 0.57em)` and `max(8px, 0.4em)`, unchanged at default size | `phone-text-250-bands-sheet04.png` in `private/fix-stage-2/sheets-1/`, then `qa/layout/bands/phone-text-250-07.png` |

Fixed in the same pass because QA flagged it, not because of a sign: the toolkit's QA runner gained a check for text squeezed into a narrow column, and the first pass 7 run failed it at 200 and 250 percent text on the status line, which was hidden in a 1 px box after loading (49 of 51; the report is `qa/history/qa-report-2026-12-01T01-13-52-539Z.json`). The status line now keeps its own box and is clipped away, and screen readers still read it. The second pass 7 run passed 51 of 51, and the layout check, with new checks for hidden table columns, content past a card's edge and arm bars of different lengths, passed 45 of 45.

## Checked and not found

- Surfaces and color: no hue gradients, gradient text, glows, colored shadows, blobs or neon borders. One neutral ramp per scheme, three text roles, one accent (primary action, the key figure, the control arm). The two player inks appear only on the board, its legend and the masthead mark.
- Type: headings at weight 520, body 400 to 600, sentence case, no tracked uppercase labels, no italic emphasis, tabular figures throughout.
- Icons: no emoji. One set (Lucide), one size (16px).
- Copy: no exclamation marks, greetings, hype words or unchecked claims. Every number in the page text is a claim display value or a listed structural number.
- Components: one quiet text badge, "Inconclusive", kept because it is the sealed class of the result. Charts use one accent and muted labels.
- Motion: no loops, pulses or entrance animations. Playback is user-started, finite and pausable.
- Template check: swapping in another study's name would not fit, because the first screen is this game's two-sided board with its real walls.

## Left as is

- Nothing from the earlier list: the icon stroke and the double hairline are items 20 and 21 above.
- The labels drawn inside the decision ruler and the pair strip keep their default size when the page text is enlarged, as the third stage 20 observed (its item 8). They are SVG text placed for each chart width, and browser zoom enlarges them with the rest of the page. The ruler's values are also in "The ruler as a table", which restacks at large text, and the strip's counts are in its caption and the line under it.

## Follow-up review on 30 December 2026

I reviewed fresh desktop, dark-theme, phone, tablet, expanded-detail, large-text and interaction captures against the same signs list. The two-ink maze board, asymmetrical opening, restrained green accent and finite pair playback still fit this study. I left that direction in place.

One new defect appeared at 250 percent phone text. The case-packet button extended about 4 CSS pixels past the card. Its horizontal padding now scales down at narrow widths in `website/src/styles.css`. The fresh 250 percent layout run keeps the control inside the card. The review also checked the landmark semantics after the result and case panels became named sections. Axe reports no WCAG A/AA violations in light or dark mode. It leaves one contrast check incomplete because it cannot infer the background behind the chart SVG text; every declared text and non-text pair in `palette.json` was checked separately in `qa/contrast.txt`.

The latest browser run passed 43 of 43 checks, including all 15 inspector actions. The responsive layout run passed 45 of 45 checks across desktop, tablet, phone, 200 percent tablet text, 250 percent phone text and the 404 page. Current captures remain local test evidence and are not committed as image files.
