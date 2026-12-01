# Instructions for AI coding agents

The rules for this repo are in [CLAUDE.md](CLAUDE.md); they apply to every agent (Kilo, Codex,
Cursor, Copilot, Claude, ...). Read it before editing anything under `docs/`.

**Working with the HEE data, manuscript numbers or map figures?** Read `methods/sense_check_v3b.md` first.
Since 1 Dec 2026 the analysis base is **v3b (56,373 studies)**: v3 minus 3,525 oddly coded records (eligibility
not confirmed, no usable evaluation type, or a type the paper excludes), which are flagged, not deleted, and
must not be used in analyses, the manuscript or the map. Read it with `read_master()` from
`scripts/hee_paths_v3b.py`. The live map was rebuilt on v3b on 1 Dec 2026 (run builders with `HEE_BASE=v3b`, e.g.
`HEE_BASE=v3b python scripts/rebuild_v3_v2.py --install`); the manuscript is being updated to match.

Wellcome priority themes page: read README "Read first: Wellcome priority themes page" before
changing it. The **final** design is v3.9 (agreed 30 Nov 2026, builder `_v14.py`); the current page is v3.14
(`wellcome_priority_themes-v3.14.html`), the same design and wording on the HEE v3b data (56,373), built with
`scripts/build_wellcome_analysis_gbd_v16.py`; it is also the last Thematic analysis section on the
live map (`docs/figures/wellcome_priority_themes.html`). Its design, wording and scope decisions (GBD codes
only, no Climate & Health, no "added on review" studies) are settled and must not be reverted. v3.10 (v15
builder) is superseded. Do not rebuild with v6 or older builders.

Short version: pushing to `main` deploys the live site. Pull first; make small in-place edits to
`docs/app.js` and `docs/index.html` (never rewrite them or paste in an older copy); run
`python scripts/check_site_features.py` and make sure it prints OK; never force-push.
Never put API keys, tokens or passwords in any file (use environment variables); run
`python scripts/check_secrets.py` before committing.
