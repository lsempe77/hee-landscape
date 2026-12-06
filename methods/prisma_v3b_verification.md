# Figure 1: consolidated eligibility exclusions, 3 December 2026

Current visual code: `scripts/build_selection_flow_v6.py`. Outputs: `exports/manuscript_figure1_v1/figure1_prisma.{png,pdf,svg}` and `verification.json`. Manuscript-only update; no live-map installation or publication is performed.

## Current presentation and arithmetic

The figure combines extraction eligibility exclusions (11,705) and subsequent eligibility-check exclusions (3,549) into **15,254 records excluded following additional eligibility and scope checks**. There is no separate final-check box or intermediate 59,898-publication stage in the displayed flow. Original operational subtotals remain in verification metadata for provenance. The Results paragraph reports the combined outcome of eligibility checks as 57,026 records retained (68,577 - 15,254 + 3,703), followed by removal of 677 duplicate publications to reach 56,349; the detailed exclusion and recovery counts remain in the figure.

**68,577 retained after screening - 15,254 eligibility exclusions + 3,703 recovered records - 677 duplicate publications = 56,349 included publications.**

The eight displayed reasons sum to 15,254: no comparison of alternatives, 5,297; costs not evaluated, 2,707; no research study reported, 2,170; review without economic evidence, 933; non-clinical consequences, 250; eligibility not confirmed, 2,245; no usable evaluation type, 69; excluded evaluation types, 1,583. The last category combines 348 original cost-minimisation exclusions with 1,235 later exclusions for cost-minimisation, budget impact or cost of illness. These are a disjoint accounting partition, not overlapping sense-check rule frequencies.

`hee_paths_v3b.read_master()` confirms 56,349 included publications: 46,261 economic evaluations and 10,088 standalone reviews. Historical screening counts come from `build_selection_flow_v4.py`; records were not independently re-screened in this task. The consolidated display summarises checks and does not assert a new operational order or invent intermediate cohort counts.

## Manuscript and figure checks

The Results paragraph is replaced as a tracked revision. Earlier corrections to the Summary and overall/evaluation totals remain. All comments and paragraph text outside the requested flow paragraph are preserved. Relative to the previous PRISMA version, only `word/document.xml` and the Figure 1 PNG change inside the DOCX package. The preceding manuscript is retained under `data/backups/`.

The current figure is embedded in both `data/HEE_manuscript-Nov-30-2026.docx` and the dated `HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026.docx` deliverable. Private manuscripts are not added to Git. `scripts/update_manuscript_prisma_v2.ps1` applies the consolidation; v1 remains the initial layout/count-update helper.

Text bounds and stage arithmetic are checked before PNG, PDF and SVG export. Native Word rendering confirms 20 pages, with Figure 1, caption and PRISMA source note together on page 10. All pages are rendered and checked for out-of-page text; the updated Results paragraph on page 9 and Figure 1 on page 10 are visually inspected. Other page text is unchanged from the previously inspected manuscript. Renderer: `scripts/render_manuscript_word_v1.ps1`.

The preceding separate-stage figure is archived in `Archive/exports/figure1_before_consolidated_exclusions_20261203/`, with its v5 builder and prior method note also archived. The current presentation uses v6 and the combined 15,254-exclusion total.
