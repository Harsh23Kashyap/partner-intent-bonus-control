# UI review

**Audited:** 31 December 2026
**Baseline:** `UI-SPEC.md`
**Screenshots:** Refreshed at desktop, tablet, phone, expanded details, 200 percent tablet text, 250 percent phone text and interaction states. The dated summary is in `qa/refresh-2026-12-31.json`; screenshots are in the refresh session evidence folder.

## Pillar scores

| Pillar | Score | Finding |
|---|---:|---|
| Copywriting | 4/4 | The result, uncertainty, sample size and study limits appear in plain language. The empty and retry states give a next step. |
| Visuals | 4/4 | The paired-wall board gives the page a subject-specific visual anchor. The result and inspector lead, with the charts and methods below. |
| Color | 4/4 | Light and dark palettes keep text and controls legible. Declared pairs meet their recorded contrast thresholds. |
| Typography | 4/4 | Bricolage Grotesque and IBM Plex Sans separate headings from analysis. Large-text views were tested at 200 and 250 percent. |
| Spacing | 4/4 | The inspector, tables, charts and action controls stay within the layout from 390 to 1440 pixels, including large-text views. |
| Experience design | 3/4 | Filters, listbox movement, playback, saved-data errors, retry and export work in browser checks. A manual macOS VoiceOver session remains to be done. |

**Overall: 23/24**

## Fresh hosted checks

Lighthouse 13.9.1 on the live GitHub Pages URL scored 100 for performance, accessibility, best practices and SEO on both desktop and mobile. Desktop LCP was 0.3 s, CLS 0.004 and TBT 0 ms. Mobile LCP was 1.0 s, CLS 0 and TBT 40 ms. These are lab measurements, not field data. The dated report is `qa/refresh-2026-12-31.json`.

The refreshed layout runner passed 45 of 45 checks, including 320, 390, 768 and 1440 pixel widths, 200 percent tablet text, 250 percent phone text, chart labels, case bars, focus placement and the custom 404 page. Eight axe runs recorded zero WCAG 2.1 A/AA violations. Axe left the SVG chart background contrast check incomplete on seven views because it could not infer the SVG background. The declared chart color pairs are recorded in `qa/contrast.txt`.

The live interaction run passed 17 checks for filtering, keyboard list movement, changing board side, case navigation, JSON export, playback, reset, dark mode, reduced motion, 320/390 pixel overflow and the custom 404 page. That route correctly returns HTTP 404, which Chrome logs as the document's failed request. No other request failed. A manual VoiceOver session remains outstanding.

## Priority follow-up

1. Run a manual VoiceOver pass through the opening result, filter groups, pair list, board switch, playback and case-packet export.
2. Re-run the link and browser checks after any future content or route change.

## Detailed findings

### Pillar 1: Copywriting (4/4)

`index.html` lines 29–40 names the study question, headline result and uncertainty. The 405-pair inspector is described at lines 53–55. Lines 45–47 provide an error message and a Retry action. The case list and chart labels use direct terms tied to the study. No development-tool credits appear in the rendered text.

### Pillar 2: Visuals (4/4)

The opening uses a result column beside the two-sided maze in `index.html` lines 26–50. `src/board.ts` draws the two players' private wall sets in separate inks, with shared walls in the body color. `src/charts.ts` draws the decision ruler and pair strip, and provides table alternatives. There are no decorative loops competing with the evidence.

### Pillar 3: Color (4/4)

`palette.json` declares the text and chart pairs. `qa/contrast.txt` records light and dark ratios, including the 4.5:1 text threshold and 3:1 non-text threshold. Axe found zero WCAG A/AA violations in light and dark mode. It left one `color-contrast` item incomplete because the SVG background could not be determined from the document tree; the SVG-related palette pairs were checked manually.

### Pillar 4: Typography (4/4)

`UI-SPEC.md` records the heading and body font pair and the page's type scale. `src/styles.css` keeps controls at a minimum 44-pixel height and scales button padding at narrow widths. The 200 and 250 percent text captures were included in the layout checks.

### Pillar 5: Spacing (4/4)

`src/styles.css` uses the shared content width and responsive grids for the opening, inspector, charts and methods. The 31 December layout report records 45 passed and 0 failed checks at desktop, tablet, phone and large text sizes. The mobile export control that exceeded its card by about 4 CSS pixels at 250 percent text now uses responsive horizontal padding.

### Pillar 6: Experience design (3/4)

`src/main.ts` owns loading, saved-data validation, filters, pair selection, board view, the inspector and export. The interface has explicit loading, error, retry and no-match states. The keyboard listbox uses arrow-key navigation, and the browser run checked 29 focus stops, all visible, with the skip link first. Playback is user-started, finite and pausable, and the reduced-motion view keeps the saved data available. Browser accessibility-tree and axe checks passed. Native VoiceOver has not yet been run.

## Files audited

- `website/index.html`
- `website/404.html`
- `website/src/main.ts`
- `website/src/board.ts`
- `website/src/charts.ts`
- `website/src/styles.css`
- `website/UI-SPEC.md`
- `website/palette.json`
- `qa/qa-report.json`
- `qa/refresh-2026-12-31.json`
- `qa/contrast.txt`
