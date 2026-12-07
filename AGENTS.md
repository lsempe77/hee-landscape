# Instructions for AI coding agents

The rules for this repo are in [CLAUDE.md](CLAUDE.md); they apply to every agent (Kilo, Codex,
Cursor, Copilot, Claude, ...). Read it before editing anything under `docs/`.

**Working with the HEE data, manuscript numbers or map figures?** Read `methods/sense_check_v3b.md` first.
Since 1 Dec 2026 the analysis base is **v3b (56,349 studies)**: v3 minus 3,549 oddly coded records (eligibility
not confirmed, no usable evaluation type, or a type the paper excludes), which are flagged, not deleted, and
must not be used in analyses, the manuscript or the map. Read it with `read_master()` from
`scripts/hee_paths_v3b.py`. The live map was rebuilt on v3b on 1 Dec 2026 (run builders with `HEE_BASE=v3b`, e.g.
`HEE_BASE=v3b python scripts/rebuild_v3_v2.py --install`). Manuscript and appendix: tracked-change drafts on v3b
(`HEE_manuscript-Dec-01-2026-v3b.docx`, `Appendix-HEE-manuscript-12-01-2026-v3b.docx`, held by the owner; `data/` is
not in git) made by `scripts/update_manuscript_v3b.py`; see `methods/sense_check_v3b.md` "Manuscript update".

**Writing anything readers see on the map?** Read README "Reader-facing text rules" first: no internal details (script or file names, versions, build or coding dates, "manuscript rule", "sense check"), plural **L&MICs**, manuscript denominators. Caption wording rules live in `scripts/clean_map_wording_v2.py`; run it after any builder. `check_site_features.py` blocks pushes that bring old wording back.

**Funder types stay.** The map and the manuscript show funders by type (government and multilateral, academic and
non-profit, private companies; SME request, confirmed with Lucas on 1 Dec 2026). Dropping them to match an older
draft was a mistake; do not remove them again. Classification: `scripts/classify_funder_types_v4.py`
(`HEE_BASE=v3b`); map: Overview funder card and `FUNDER_TYPES_FIGURE` (protected in `check_site_features.py`).

Wellcome priority themes page: read README "Read first: Wellcome priority themes page" before
changing it. The **final** design is v3.9 (agreed 30 Nov 2026, builder `_v14.py`); the current page is v3.18
(`wellcome_priority_themes-v3.18.html`), the same design with Wellcome Trust naming on the HEE v3b data (56,349), built with
`scripts/build_wellcome_analysis_gbd_v19.py`; it is also the last Thematic analysis section on the
live map (`docs/figures/wellcome_priority_themes.html`). Its design, wording and scope decisions (GBD codes
only, no Climate & Health, no "added on review" studies) are settled and must not be reverted. v3.10 (v15
builder) is superseded. Do not rebuild with v6 or older builders.

Short version: pushing to `main` deploys the live site. Pull first; make small in-place edits to
`docs/app.js` and `docs/index.html` (never rewrite them or paste in an older copy); run
`python scripts/check_site_features.py` and make sure it prints OK; never force-push.
Never put API keys, tokens or passwords in any file (use environment variables); run
`python scripts/check_secrets.py` before committing.

Wellcome Trust naming (owner, 2 Dec 2026): the current v3.16 page uses Wellcome Trust; WT is permitted
in compact labels after definition. Builder v17 preserves v3.9 design and v3b counts. Copy v18 to v19 for future changes.

Figure 4: read `methods/figure4_current_decisions.md` first. Current outputs use **22 causes MAIN,
16 causes APPENDIX**, absolute KLD in panel 4c, 2010-2023, no COVID shading/source-paper dot.
Rebuild/validate with `python scripts/run_figure4_validation_v2.py` (builder v3, renderer v7,
independent verifier v3 plus actual SVG-curve checks). Old scripts, specs and figures are in
Figure 4 archive subfolders; do not restore old axes/roles or use archived renderers.

Figure 4 population (owner, 3 Dec 2026): all current KLD figures use economic evaluations only, excluding standalone reviews; retain hybrid papers reporting an original evaluation. Weighted companions retain annual curves and add publication-weighted mean annual KLD. See the current decisions file.


Reader wording update (4 Dec 2026): current page v3.17, builder v18. Displayed source text omits dataset and script versions; analysis counts and scope are unchanged. Earlier v3.16 is archived. Future changes should copy v18 to a new version.

Reader text check (7 Dec 2026): Wellcome page now **v3.18**, builder **v19** (Sources line without internal file names or dates; counts unchanged); v3.17 is archived. Copy v19 for future changes. Caption wording rules live in `scripts/clean_map_wording_v2.py`; add new rules there, not to v1.
