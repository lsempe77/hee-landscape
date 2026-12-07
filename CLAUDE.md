# Working on the HEE evidence map

Read this before editing anything under `docs/`. AGENTS.md says the same for other AI tools.

**Anything pushed to `main` goes live** at <https://3ieimpact.pages.dev/hee/>. Several people
(and their AI agents) push to this repo, so the main risk is undoing someone else's recent
design work without noticing.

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

**Working on the Wellcome priority themes page?** Read README "Read first: Wellcome priority themes
page" before anything else, then "Start here" in
`exports/wellcome_themes_standalone_2026-11-25_v3/wellcome_dashboard_v3_report.md`. The **final** design is
v3.9 (agreed 30 Nov 2026, builder `scripts/build_wellcome_analysis_gbd_v14.py`, now in `Archive/`). The current
page is **v3.18** (`wellcome_priority_themes-v3.18.html`): the same design with Wellcome Trust naming on the HEE v3b data (56,349; v3.13-v3.14
on v3 data is archived), built with `scripts/build_wellcome_analysis_gbd_v19.py` and `export_wellcome_standalone_v3.py`. Its design and wording
are final, and a copy is the last Thematic analysis section on the live map
(`docs/figures/wellcome_priority_themes.html`, `WELLCOME_FINAL_SECTION` in `docs/app.js`). v3.10 (v15
builder, banner link removed) is superseded. Its scope decisions are settled and must not be reverted:
- GBD codes only, the same rule for every funder;
- no Climate & Health;
- no studies "added on review" (◆);
- Wellcome's four Infectious Disease focus areas and its Mental Health focus.

Do not rebuild with v6 or older builders, which bring back the superseded v2 design. Never edit the
exported HTML by hand.

## Do not overwrite recent design features

1. **Pull first.** Run `git pull` before you start editing, and again before you push.
2. **Edit `docs/app.js` and `docs/index.html` in place, with small targeted edits.** Never
   rewrite or regenerate either file wholesale, and never paste in a copy from another
   folder, branch, chat, or an earlier version.
3. **Protected features** are listed in `FEATURES` in `scripts/check_site_features.py`
   (for example: each Overview card links to the right place: Studies → cumulative
   publication trend, the others → their Thematic analysis page via `TILE_THEME`; theme
   pages repeat their Overview cards; DOI links in study lists; CSV download progress bar;
   the Explorer HALY filter opens on "All"). Keep them working unless the user explicitly
   asks to change one.
4. **Run `python scripts/check_site_features.py`** after editing `docs/`. It must print OK.
   If it fails, restore what you removed (see `git log -p docs/app.js`); do not edit the
   check to make it pass unless the user asked for that feature to be removed or changed.
5. **When you add a design feature** colleagues should not lose, add an entry to `FEATURES`
   and a line to README "Latest updates" in the same commit.
6. **Bump `BUILD`** in `docs/app.js` and the matching `app.js?v=` in `docs/index.html` on every
   change to the site, including data-only changes (the check verifies they match).
7. **Never force-push `main`**, and never use `git push --no-verify` unless the user asks.
8. When a merge conflict touches `docs/app.js` or `docs/index.html`, keep both sides' features;
   do not resolve it by taking one whole side.

## Never commit secrets

The repo, the fork and the site are public, and git history keeps everything ever pushed.

- Read API keys (OpenRouter etc.) from environment variables, e.g.
  `os.environ["OPENROUTER_API_KEY"]`; never write a key, token or password into a script,
  notebook, log, output file or commit message. Local `.env` / `.Renviron` files are gitignored.
- Run `python scripts/check_secrets.py` before committing new scripts or outputs; it must print OK.
  (The pre-push hook runs it on every push to every remote.)
- If a real key is ever found in a commit, tell the user to revoke it with the provider first;
  deleting it from the repo afterwards does not make it safe.

## Other house rules

- Don't top-level-access `db` in `docs/app.js`; test startup in headless Chrome.
- Save substantial script changes as a new versioned copy (`*_v2.py`) rather than editing in place.
- Wording: the base includes reviews, so say "studies" or "economic evidence", not
  "economic evaluations"; keep site denominators the same as the manuscript.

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
