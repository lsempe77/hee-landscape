"""Tracked-change edits to the 6 Dec 2026 manuscript and appendix after the Schmallenbach replication check (6 Dec 2026).

Appendix (Appendix-HEE-manuscript-DEC-6-2026.docx):
  - Figure S2 image swapped (tracked delete + insert) for the 16-cause weighted figure with the Schmallenbach et al.
    line in 4b, cropped above its built-in footer exactly as the old S2 was
    (exports/figure4_v1/figure4_styled_16causes_schmallenbach_weighted_nofootnote.png);
  - S2 note: tracked "Schmallenbach:" entry; KLD results paragraph: tracked sentences comparing the two series.
Manuscript (HEE_manuscript-DEC-6-2026.docx), sentences flagged in methods/figure4_schmallenbach_method_check_v1.md:
  - Figure 4c paragraph: "closely follows the research-fixed scenario" holds to 2021, not at 2023; drop causal reading;
  - Discussion: "align somewhat more closely" holds 2010-2019; gap closes by 2021.

Inputs are unpacked copies already passed through the docx skill's merge_runs.py. Outputs are NEW files next to the
originals (originals untouched). Numbers come from exports/figure4_v1 CSVs and are asserted before use.
Usage: python scripts/update_manuscript_schmallenbach_v1.py <unpacked_appendix_dir> <unpacked_manuscript_dir>
then zip each dir to the output names printed below.
"""
from pathlib import Path
import re
import shutil
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "exports" / "figure4_v1"
AUTHOR = "Claude (Schmallenbach update)"
DATE = "2026-12-06T00:00:00Z"
NEW_IMG = EXP / "figure4_styled_16causes_schmallenbach_weighted_nofootnote.png"
_id = [9000]


def nid():
    _id[0] += 1
    return _id[0]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def run(rpr, text, deleted=False):
    tag = "w:delText" if deleted else "w:t"
    return f'<w:r>{rpr}<{tag} xml:space="preserve">{esc(text)}</{tag}></w:r>'


def ins(xml):
    return f'<w:ins w:id="{nid()}" w:author="{AUTHOR}" w:date="{DATE}">{xml}</w:ins>'


def dele(xml):
    return f'<w:del w:id="{nid()}" w:author="{AUTHOR}" w:date="{DATE}">{xml}</w:del>'


def replace_in_t(doc, old, new_parts):
    """Within the single <w:t> that contains `old`, track-delete `old` and track-insert new_parts.

    new_parts: list of (text, extra_rpr) where extra_rpr is e.g. '<w:vertAlign w:val="superscript"/>' or ''.
    The run is split at the <w:t> only, so other run content (fldChar, instrText) stays in place and in order.
    """
    assert doc.count(esc(old)) == 1, f"expected exactly one match: {old[:60]}"
    i = doc.find(esc(old))
    ts = doc.rfind("<w:t", 0, i)
    te = doc.find("</w:t>", i) + len("</w:t>")
    rs = max(doc.rfind("<w:r>", 0, ts), doc.rfind("<w:r ", 0, ts))
    rpr = re.match(r"<w:r[^>]*>(<w:rPr>.*?</w:rPr>)?", doc[rs:]).group(1) or ""
    tstart = doc.find(">", ts) + 1
    before, after = doc[tstart:i], doc[i + len(esc(old)):te - len("</w:t>")]
    base = rpr[len("<w:rPr>"):-len("</w:rPr>")] if rpr else ""
    added = "".join(run(f"<w:rPr>{base}{x}</w:rPr>", t) for t, x in new_parts if t)
    mid = ""
    if old:
        mid += dele(run(rpr, old, deleted=True))
    if added:
        mid += ins(added)
    piece = (f'<w:t xml:space="preserve">{before}</w:t></w:r>' + mid + f"<w:r>{rpr}"
             + f'<w:t xml:space="preserve">{after}</w:t>')
    return doc[:ts] + piece + doc[te:]


def numbers():
    k22 = pd.read_csv(EXP / "kld_annual_22.csv").set_index("year")
    k16 = pd.read_csv(EXP / "kld_annual_16.csv").set_index("year")
    s = pd.read_csv(EXP / "schmallenbach_fig2_kld_16causes.csv", comment="#").set_index("year")
    gap = (s.mean_kld - k16.kld_observed.loc[s.index]).round(2)
    assert round(k22.kld_observed[2021], 3) == 0.199 and round(k22.kld_research_fixed[2021], 3) == 0.204
    assert round(k22.kld_observed[2023], 3) == 0.226 and round(k22.kld_research_fixed[2023], 3) == 0.164
    assert gap.loc[2010:2019].min() == 0.05 and gap.loc[2010:2019].max() == 0.11
    assert gap[2020] == 0.02 and gap[2021] == 0.01
    assert round(k16.kld_observed[2021], 3) == 0.172 and round(s.mean_kld[2021], 3) == 0.182


def appendix(d):
    p = d / "word" / "document.xml"
    doc = p.read_text(encoding="utf-8")
    sup = '<w:vertAlign w:val="superscript"/>'
    # 1. Image swap in the paragraph after the S2 caption
    old_name = 'name="fig_S2_16causes_weighted_nofootnote.png"'
    assert doc.count(old_name) == 1
    rs = doc.rfind("<w:r>", 0, doc.find(old_name))
    re_ = doc.find("</w:r>", rs) + len("</w:r>")
    old_run = doc[rs:re_]
    assert "<w:drawing>" in old_run and 'r:embed="rId16"' in old_run
    rels = d / "word" / "_rels" / "document.xml.rels"
    rx = rels.read_text(encoding="utf-8")
    rid = "rIdSchm1"
    assert rid not in rx
    media = d / "word" / "media" / "image_schm_s2.png"
    shutil.copyfile(NEW_IMG, media)
    rx = rx.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/'
                    f'officeDocument/2006/relationships/image" Target="media/image_schm_s2.png"/></Relationships>')
    rels.write_text(rx, encoding="utf-8")
    from PIL import Image
    w, h = Image.open(NEW_IMG).size
    cx = 5724000
    cy = round(cx * h / w)
    new_run = (old_run.replace('r:embed="rId16"', f'r:embed="{rid}"')
               .replace(old_name, 'name="fig_S2_16causes_schmallenbach_weighted_nofootnote.png"')
               .replace('wp:docPr id="865407576" name="Picture 865407576"', 'wp:docPr id="865407999" name="Picture 865407999"')
               .replace('cy="3462580"', f'cy="{cy}"'))
    new_run = re.sub(r' wp14:anchorId="[^"]*" wp14:editId="[^"]*"', "", new_run)
    doc = doc[:rs] + dele(old_run) + ins(new_run) + doc[re_:]
    # 2. S2 note: add the Schmallenbach entry after the weighted-mean sentence
    end = "study–cause links are not the weights."
    assert doc.count(end) == 1
    i = doc.find(end) + len(end)
    j = doc.find("</w:r>", i) + len("</w:r>")
    rpr = '<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
    note = (run(rpr + "</w:rPr>", " ") + run(rpr + "<w:b/></w:rPr>", "Schmallenbach:")
            + run(rpr + "</w:rPr>", " KLD published by Schmallenbach and colleagues")
            + run(rpr + sup + "</w:rPr>", "11")
            + run(rpr + "</w:rPr>", " for all life science and medical literature (Source Data, Fig. 2), 2010–2021: "
                  "PubMed articles coded to the same 16 causes by MeSH terms, geolocated first authors, GBD 2021 DALYs, "
                  "mean over simulated DALY draws. Shown for context; the literature, cause coding and burden "
                  "estimates differ."))
    doc = doc[:j] + ins(note) + doc[j:]
    # 3. KLD results paragraph
    old = "weighted mean 0.178; figure S2)."
    assert doc.count(old) == 1
    i = doc.find(old) + len(old)
    j = doc.find("</w:r>", i) + len("</w:r>")
    rs = doc.rfind("<w:r>", 0, i)
    rpr = re.match(r"<w:r>(<w:rPr>.*?</w:rPr>)", doc[rs:]).group(1)
    base = rpr[len("<w:rPr>"):-len("</w:rPr>")]
    add = (run(rpr, " Figure S2 also shows the KLD published by Schmallenbach and colleagues for all life science and "
                    "medical literature over the same 16 causes, 2010–2021.")
           + run(f"<w:rPr>{base}{sup}</w:rPr>", "11")
           + run(rpr, " Their values were 0.05–0.11 higher than ours in each year from 2010 to 2019, and 0.02 and 0.01 "
                      "higher in 2020 and 2021. The literature, cause coding and GBD round differ, so this comparison "
                      "is descriptive."))
    doc = doc[:j] + ins(add) + doc[j:]
    p.write_text(doc, encoding="utf-8")


def manuscript(d):
    p = d / "word" / "document.xml"
    doc = p.read_text(encoding="utf-8")
    doc = replace_in_t(doc, "Since the observed trend closely follows the scenario with research fixed and DALYs changing, ",
                       [("Until 2021, the observed trend closely followed the scenario with research fixed and DALYs "
                         "changing (KLD 0·199 vs 0·204 in 2021), ", "")])
    doc = replace_in_t(doc, "improvement in alignment over the period is more attributable to",
                       [("consistent with improvement in alignment over that period coming more from", "")])
    doc = replace_in_t(doc, "distribution than a reallocation", [("distribution than from a reallocation", "")])
    doc = replace_in_t(doc, "diseases with a greater DALY share.",
                       [("diseases with a greater DALY share. By 2023 the two had diverged (0·226 vs 0·164). The "
                         "scenarios describe how alignment changed, not why.", "")])
    doc = replace_in_t(doc, "health economic evaluations align somewhat more closely with disease burden than the broader "
                            "life science and medical literature (SMA, Fig S2).",
                       [("from 2010 to 2019 health economic evaluations aligned somewhat more closely with disease burden "
                         "than the broader life science and medical literature, although the gap narrowed and the two "
                         "were similar by 2021, the last year compared (KLD 0·172 vs 0·182; SMA 17, Fig S2).", "")])
    p.write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    numbers()
    appendix(Path(sys.argv[1]))
    manuscript(Path(sys.argv[2]))
    print("edited; zip to DEC-6-Manuscript/Appendix-HEE-manuscript-DEC-6-2026-schmallenbach-v1.docx and "
          "DEC-6-Manuscript/HEE_manuscript-DEC-6-2026-schmallenbach-v1.docx")
