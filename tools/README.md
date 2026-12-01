# tools

`check_export.py` checks a case packet downloaded from the site. It confirms the packet's data hash and package version against the built `website/dist/data.json`, its claim ids against `claims.json`, the episode file hash against the passed validation record, and every pair and episode field against `results/eval-cohort.json` and `results/extension/run-1/episodes.jsonl`.

```sh
python3 tools/check_export.py qa/exports/pair-67-case-packet.json             # PASS or FAIL lines, exit 0 or 1
python3 tools/check_export.py qa/exports/pair-67-case-packet.json --selftest  # six planted corruptions must each be rejected
```

Run both from the package folder after `npm run build` in `website/`.

`layout_check.mjs` checks what the QA runner's config cannot express, on the built site at 390, 768 and 1440 px and at 200 percent text on a tablet and 250 percent on a phone:

- chart labels clear each other and the chart lines
- no word breaks inside the word, in `main` and `footer`, at every view and text size, on the study page and on the 404 page
- no table column sits outside its scroll region's box, where it would stay hidden until the reader scrolls sideways
- nothing in a card runs past the card's padding edge (chart internals and the inside of scroll boxes are left to the checks above)
- the three arm bars of a pair have one track length, so their fills share one scale
- the skip link stays hidden until it has focus, on the study page and on the 404 page
- a page taller than 16,000 px is captured in 4,096 px bands in `qa/layout/bands/`, because one full-page capture in Chrome repeats its first 16,384 px; the check confirms the bands cover the page and that no two bands have the same pixels

```sh
node tools/layout_check.mjs                      # writes qa/layout-check.json, qa/layout/*.png and qa/layout/bands/*.png; exit 0 or 1
node tools/layout_check.mjs . --out <new folder> # the same, written somewhere else
```

It takes Playwright from the toolkit's QA install (`$PRT_TOOLKIT/qa`, default `../../toolkit/qa`) or from a `node_modules` folder above `tools/`, and drives Google Chrome.
