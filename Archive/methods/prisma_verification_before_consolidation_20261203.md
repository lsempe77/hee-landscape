# Old ver: Figure 1 and manuscript PRISMA update: 3 December 2026

Current visual builder: `scripts/build_selection_flow_v5.py`. Output: `exports/manuscript_figure1_v1/figure1_prisma.{png,pdf,svg}` and `verification.json`. This update writes manuscript outputs only and does not install or publish a replacement live-map figure.

## Numerical checks

Established screening counts are retained from `build_selection_flow_v4.py`. Arithmetic is checked at every stage:

- 1,625,938 identified minus 451,236 duplicates = 1,174,702 unique records.
- Minus 20,652 pre-2010 records = 1,154,050 available.
- Minus 736,156 not read = 417,894 screened.
- Minus 349,317 screening exclusions = 68,577 retained.
- Minus 11,705 extraction eligibility exclusions = 56,872 retained.
- Plus 3,703 recovered on re-reading 64,944 exclusions = 60,575 retained.
- Minus 677 duplicate publications = 59,898 before final validation.
- Minus 3,549 final exclusions = **56,349 included publications**.

The final exclusions are a disjoint accounting partition: eligibility not confirmed, 2,245; no usable evaluation type after the earlier rule, 69; excluded evaluation types, 1,235. This must not be confused with overlapping counts for individual sense-check rules in `sense_check_v3b.md`.

`hee_paths_v3b.read_master()` independently confirms the included base and its partition into 46,261 economic evaluations and 10,088 standalone reviews. The historical screening-stage records were not independently reconstructed from raw screening decisions in this task; those stage counts come from the established flow.

The category previously labelled "Not a study" (2,170) is displayed as **"No research study reported"**. This is a wording clarification; records have not been reclassified. "Excluded at extraction (LLM eligibility check)" distinguishes that stage from the later final validation.

## Figure checks

The figure is redrawn in two columns, with larger type and a full-width recovery box. Every box's text extent is checked against its boundaries before export. The final count and all intermediate totals appear explicitly. PNG is exported at 400 dpi; PDF and SVG preserve vector text.

In Word the diagram occupies a dedicated portrait page, approximately 6.55 by 9.52 inches, rather than the original 6.26 by 7.66 inches. Narrower margins apply only to that figure section. The final render places the diagram, caption and PRISMA citation together, without the isolated source-note page found and corrected during QA.

## Manuscript edits and checks

The private input is `data/HEE_manuscript-Nov-30-2026.docx`. A backup is held under `data/backups/`; the uploaded path is updated and a dated `HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026.docx` copy is provided. Neither manuscript is added to Git.

Eight tracked numeric replacements update the Summary, Added value, Results flow paragraph and repeated overall/evaluation totals: 56,373 to 56,349; 46,285 to 46,261; and, within the flow paragraph, 3,525 to 3,549 and 45 to 69. Other analyses and their embedded figures are not refreshed by this edit.

The updater preserves the original comments and all existing revisions, adding eight tracked insertions and eight tracked deletions. Only `word/document.xml` and `word/media/image1.png` change inside the DOCX package. The original one-cell Figure 1 table is replaced by inline figure/caption paragraphs to support the enlarged page layout while retaining its bookmark and comment anchors.

The document is rendered with Microsoft Word because the bundled LibreOffice renderer is unavailable in this environment. All 20 resulting pages are rasterised and visually inspected, and page text bounds are checked programmatically. The updated summary, flow paragraph and Figure 1 are checked at readable scale. This is layout and targeted count verification, not a scientific or editorial audit of the rest of the manuscript.

Reproducible editing/rendering helpers: `scripts/update_manuscript_prisma_v1.ps1` and `scripts/render_manuscript_word_v1.ps1`. Detailed private edit/render logs remain under `tmp/prisma_update/`.
