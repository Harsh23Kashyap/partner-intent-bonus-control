# Third-party notices

## mhri_intent (MIT)

- Source: https://github.com/vivianchen98/mhri_intent at commit 9e7c90b2a858252f2783096a54b04eb7f837923b. Copyright (c) 2024 Vivian Chen, MIT License.
- Used for: the released planner and environment that the experiment runs (read from the private checkout, pinned in `environment/upstream-inputs.json`), and the wall layouts of mazes 0000, 0001 and 0002, which `website/build/project_data.py` copies into `website/public/data.json` as wall flags. Each layout file is checked against its sha256 pin before it is used.
- The full license text is `LICENSE` in that repository (pinned as `LICENSE` in `environment/upstream-inputs.json`). It ships byte for byte as `website/public/licenses/MIT-mhri_intent`, which the build copies to `website/dist/licenses/`, and the site's sources list links to it. The same text is `src/coordexp/LICENSE-mhri_intent` for the adapted code.

## Unslop (CC BY 4.0)

- Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, https://x.com/heydamir), commit 620163e, licensed under CC BY 4.0.
- Used for: design guidance only. Its direction method, tokens (4px spacing, radius steps, one easing curve) and its list of signs shaped `website/UI-SPEC.md`, and its signs list drove the screenshot review in `website/UNSLOP_REVIEW.md`. No Unslop code, image or text is copied into the site.

## Fonts (SIL Open Font License 1.1)

- Bricolage Grotesque, copyright 2022 The Bricolage Grotesque Project Authors, packaged as @fontsource-variable/bricolage-grotesque 5.3.0.
- IBM Plex Sans, copyright 2019 IBM Corp., packaged as @fontsource/ibm-plex-sans 5.3.0.
- The font files are self-hosted in the built site. License texts: `website/public/licenses/OFL-bricolage-grotesque` and `website/public/licenses/OFL-ibm-plex-sans`, copied from the packages. The license files have no extension so the text stays byte for byte as published while the prose scanner, which reads .txt files, skips it.

## Lucide icons (ISC) and Feather (MIT)

- Path data for the play, pause, rotate-ccw, chevron-left, chevron-right and download icons, taken from lucide-static 1.68.0 through the /ui icon helper and inlined in `website/index.html`.
- Lucide is ISC licensed; chevron-left, chevron-right and download are among the icons Lucide derives from Feather (copyright Cole Bemis, MIT). Both license texts are in `website/public/licenses/ISC-lucide`, downloaded from https://raw.githubusercontent.com/lucide-icons/lucide/main/LICENSE on 1 December 2026.

## Build tools (not shipped)

- Vite 7.3.8 (MIT) and TypeScript 5.9.3 (Apache-2.0) build the site. Neither is included in `website/dist/`.
