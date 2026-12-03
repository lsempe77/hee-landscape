# Archive: superseded analyses, figures and documentation

This is the single repository archive. Start with [current figures and analyses](../CURRENT_ANALYSES.md) for work in use today.

| Folder | Contents |
|---|---|
| `scripts/` | Superseded builders/renderers, including older manuscript and Figure 4 versions; historical entry points may retain their original paths |
| `methods/` | Superseded formula sheets, plans, code reviews, former navigation documents and v3 transition records |
| `exports/` | Older manuscript packages, all-evidence Figure 4 outputs, superseded Wellcome pages and data-version comparisons |
| `site_builds/` | Previously archived website builds; not part of the current `docs/` deployment |

The 3 December 2026 cleanup consolidated 446 file moves from scattered archive/output folders. It preserved all files under `docs/` byte for byte. [organisation_manifest_20261203.json](organisation_manifest_20261203.json) records old paths, new paths, reasons and SHA-256 values. Old Markdown document titles are labelled **Old ver**; their before/after hashes record that editorial labelling explicitly.

The archive also contains material archived before this cleanup. The historical `methods/figure4/archive_manifest.json` records the earlier Figure 4 operation; use the central organisation manifest to translate its old locations.

Do not rebuild the current site or manuscript from archived scripts. Do not treat old denominators, optional analyses or passing historical checks as evidence about the current files. Read [the organisation report](../methods/repository_organisation.md) for dependencies intentionally retained outside the archive.

Existing Git paths under lower-case `archive/` have been normalised to `Archive/`, so case-sensitive systems use the same paths as Windows. Private inputs and local temporary files are not deliverables and are not added to Git.
