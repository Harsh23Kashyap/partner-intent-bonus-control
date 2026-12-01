# Sources

Checked 30 Nov 2026. Local copies sit in `private/` and are never published.

## Paper under study

| Source | Version | License | Used for |
|---|---|---|---|
| Chen, Zhao, Chinchali, Topcu. "Human-Agent Coordination in Games under Incomplete Information via Multi-Step Intent." AAMAS 2025. PDF: https://arxiv.org/abs/2410.18242v2 | arXiv v2, 17 Feb 2025, 9 pages. sha256 `d766f25f53cf0b16694d725c5e3fcdf31955e7975deea3ea6cee8e9bedcadadf` | CC BY 4.0 (page 1 notice) | Full read of all 9 pages, figures and tables (`READ_COVERAGE.json`) |
| arXiv source archive of the same version: https://arxiv.org/e-print/2410.18242v2 | sha256 `1d4e5eb21cbc35fe9c11c20471512be852f40279657d93513f6c9628d2ee99b8` | CC BY 4.0 | Equations checked against the LaTeX; Figure 2 read from its source PDFs at 110 dpi |

## Code

| Source | Version | License | Used for |
|---|---|---|---|
| https://github.com/vivianchen98/mhri_intent | commit `9e7c90b2a858252f2783096a54b04eb7f837923b` (13 Nov 2024, "cleaned"), cloned to `private/src-clone/mhri_intent` | MIT, "Copyright (c) 2024 Vivian Chen" | Simulation code path read through EOF (2,216 lines in 14 files). Later stages run it and keep the notice. |

`pyproject.toml` names `LICENSE.txt`, but the repository's file is `LICENSE`. The license text read is the standard MIT grant.

## Novelty search

| Source | Version or date | License | Used for |
|---|---|---|---|
| Semantic Scholar Graph API, citations of arXiv:2410.18242: https://api.semanticscholar.org/graph/v1/paper/arXiv:2410.18242/citations | queried 30 Nov 2026, 7 citing records | Semantic Scholar API terms; metadata only | List of citing papers (`IDEAS.md`) |
| arXiv API, abstracts and four keyword searches: https://export.arxiv.org/api/query | queried 30 Nov 2026 | arXiv metadata is CC0 | Abstracts of the five closest papers; searches for later work on the testbed and the idea |
| Chen, Fried, Topcu. IJCAI 2024. https://arxiv.org/abs/2405.14173 | v3 | not checked; abstract only | Predecessor: single-step flags and intent as a tie-breaker |
| Chen, Zhu, De Giacomo, Topcu. "Learning to Coordinate without Communication under Incomplete Information." https://arxiv.org/abs/2409.12397 | v3 | not checked; abstract only | Related work by the same group: partner actions read as intent |
| Chen, Zhao, Chinchali, Topcu. "IG-MCTS." AAMAS 2026. https://arxiv.org/abs/2502.01857 | v2 | CC BY 4.0 (per `SELECTION.md`); abstract only here | The authors' later work in the same line |
| Zhu, He, Yuan, Liang. "GenCoord." https://arxiv.org/abs/2608.22055 | v3 | not checked; abstract only | A citing paper with a message-content control |
| Lowe, Foerster, Boureau, Pineau, Dauphin. "On the Pitfalls of Measuring Emergent Communication." AAMAS 2019. https://arxiv.org/abs/1903.05168 | v1 | not checked; abstract only | The ablation logic behind the chosen control |
| Ng, Harada, Russell. "Policy Invariance under Reward Transformations." ICML 1999 | reference [22] of the paper, not fetched | not applicable | Background on potential-based shaping |

No text from any source is copied into public files. Project page named on page 1 of the paper (https://vivianchen98.github.io/mhri_intent_aamas_page/) was not fetched.
