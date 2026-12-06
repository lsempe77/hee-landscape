"""Second round of tracked-change edits (6 Dec 2026): the 12 KLD sense-check items, each with a Word comment saying why.

Starts from the v1 files written by update_manuscript_schmallenbach_v1.py (unpacked, unchanged) and writes v2 copies.
Items (see methods/figure4_schmallenbach_method_check_v1.md, "KLD sense check"):
  1 Figure 4 caption numbered "Figure 3"   2-4 4b paragraph (rises, weighted mean wording, "persistent")
  5 Methods causal wording                 6 "actively shifting"            7 chronic respiratory "close alignment"
  8 q definition and subscript             9 Schmallenbach method clause    10 Figure 4 note: base, scenarios, "annual"
  11 "assess" -> "assesses"               12 minus signs in appendix KLD section and Table S21
plus a precise definition wherever "unsmoothed" appears (main values need no pseudo-counts: no cause lacked research).

Comments are created with the docx skill's comment.py (path in env DOCX_SKILL_SCRIPTS).
Usage: python scripts/update_manuscript_schmallenbach_v2.py <unpacked_v1_appendix> <unpacked_v1_manuscript>
"""
import os
from pathlib import Path
import re
import subprocess
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "exports" / "figure4_v1"
AUTHOR = "Claude (Schmallenbach update)"
DATE = "2026-12-06T12:00:00Z"
COMMENT_PY = Path(os.environ["DOCX_SKILL_SCRIPTS"]) / "comment.py"
_id = [9500]


def nid():
    _id[0] += 1
    return _id[0]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def run(rpr, text, deleted=False):
    tag = "w:delText" if deleted else "w:t"
    return f'<w:r>{rpr}<{tag} xml:space="preserve">{esc(text)}</{tag}></w:r>'


def comment(d, text):
    out = subprocess.run([sys.executable, str(COMMENT_PY), str(d), text, "--author", AUTHOR, "--initials", "C"],
                         capture_output=True, text=True, check=True).stdout
    return int(re.search(r'commentRangeStart w:id="(\d+)"', out).group(1))


def wrap(mid, cid):
    if cid is None:
        return mid
    return (f'<w:commentRangeStart w:id="{cid}"/>{mid}<w:commentRangeEnd w:id="{cid}"/>'
            f'<w:r><w:rPr><w:rStyle w:val="CommentReference"/></w:rPr><w:commentReference w:id="{cid}"/></w:r>')


def edit(doc, before, old, after, new, cid=None, start=0, end=None):
    """Track-replace `old` (may be empty) by `new` where before+old+after is unique inside one <w:t> (in doc[start:end])."""
    end = len(doc) if end is None else end
    key = esc(before + old + after)
    region = doc[start:end]
    assert region.count(key) == 1, f"expected one match for: {before + old + after!r} (found {region.count(key)})"
    i = start + region.find(key) + len(esc(before))
    ts = doc.rfind("<w:t", 0, i)
    assert doc[ts:ts + 5] in ("<w:t>", "<w:t "), "match not inside <w:t>"
    te = doc.find("</w:t>", i)
    assert te >= i + len(esc(old)), "match crosses a run boundary"
    rs = max(doc.rfind("<w:r>", 0, ts), doc.rfind("<w:r ", 0, ts))
    rpr = re.match(r"<w:r[^>]*>(<w:rPr>.*?</w:rPr>)?", doc[rs:]).group(1) or ""
    tstart = doc.find(">", ts) + 1
    pre, post = doc[tstart:i], doc[i + len(esc(old)):te]
    mid = ""
    if old:
        mid += f'<w:del w:id="{nid()}" w:author="{AUTHOR}" w:date="{DATE}">{run(rpr, old, True)}</w:del>'
    if new:
        mid += f'<w:ins w:id="{nid()}" w:author="{AUTHOR}" w:date="{DATE}">{run(rpr, new)}</w:ins>'
    piece = (f'<w:t xml:space="preserve">{pre}</w:t></w:r>' + wrap(mid, cid) + f"<w:r>{rpr}"
             + f'<w:t xml:space="preserve">{post}</w:t>')
    return doc[:ts] + piece + doc[te + len("</w:t>"):]


def check_numbers():
    k22 = pd.read_csv(EXP / "kld_annual_22.csv").set_index("year").kld_observed
    k16 = pd.read_csv(EXP / "kld_annual_16.csv").set_index("year").kld_observed
    rises = [y for y in k22.index[1:] if k22[y] > k22[y - 1]]
    assert rises == [2011, 2014, 2016, 2020, 2021, 2023], rises
    assert round(k22[2023], 3) == 0.226 and round(k22[2010], 3) == 0.223 and k22.idxmax() == 2011
    assert k16.idxmin() == 2019 and round(100 * (k16[2023] / k16[2010] - 1)) == -15
    a = pd.read_csv(EXP / "panel_a_ratio_22.csv").set_index(["pool", "cause"]).ratio
    assert round(a["uppermiddle_high", "Chronic respiratory diseases"], 2) == 0.84
    assert round(a["uppermiddle_high", "Maternal and neonatal disorders"], 2) == 0.93


UNSMOOTHED_NOTE = ("annual values computed from the observed shares, with no pseudo-counts added and no averaging across "
                   "years (every cause had research in every year, so none was needed);")
WHY_UNSMOOTHED = ("Defines 'unsmoothed' precisely, as a deliberate choice rather than an omission. Smoothing (adding "
                  "pseudo-counts) is only needed when a cause has no research in a year, which makes the KLD infinite; no "
                  "cause in either set lacked research in any year, so the observed shares are used as they are, which "
                  "avoids shifting shares towards rare causes. Values are annual (not averaged across years) so the "
                  "year-to-year variation stays visible. Add-one smoothing and pooled 3-year windows are reported as "
                  "sensitivity analyses (appendix Table S21) and do not change the conclusions.")


def manuscript(d):
    p = d / "word" / "document.xml"
    doc = p.read_text(encoding="utf-8")
    c = lambda t: comment(d, t)
    # 1 caption
    cap = doc.find("Research shares and trends in alignment over time")
    doc = edit(doc, "", "Figure 3. ", "", "Figure 4. ", start=cap - 400, end=cap, cid=c(
        "Caption number corrected: this is Figure 4 (research shares and alignment over time); Figure 3 is the "
        "diseases, topics and interventions figure."))
    # 2 4b trend sentence
    doc = edit(doc, "", "KLD trends downward, though with exceptions in 2016 and 2023.", "",
               "KLD varied from year to year (it rose in 2011, 2014, 2016, 2020, 2021 and 2023) around a modest downward "
               "trend: the 2023 value (0·226) was close to that of 2010 (0·223), while a linear trend across all years "
               "fell by 11·5%.", c(
                   "The original listed only two rises. KLD also rose in 2011 (0.247, the highest value of the period), "
                   "2014, 2020 and 2021, and the 2023 value (0.226) is slightly above 2010 (0.223, +1.2%), which the main "
                   "text did not report. Summaries less sensitive to single years show a modest decline (linear trend "
                   "-11.5%, pooled 2010-12 vs 2021-23 -12.2%; appendix Tables S20-S21)."))
    # 3 weighted mean wording
    doc = edit(doc, "", "a nine percent relative reduction compared to the 2010 baseline.", "", "9% below the 2010 value.",
               c("The publication-weighted mean is an average over 2010-2023, not a change over time, so it is described "
                 "as a level relative to 2010 (0.2021 vs 0.223, 9.4% lower) rather than a reduction."))
    # 4 16 causes
    doc = edit(doc, "", "a persistent decline was clearer (SMA 17, Fig S2).", "",
               "the decline was clearer (−15% from 2010 to 2023; SMA 17, Fig S2).", c(
                   "16-cause KLD was lowest in 2019 (0.149) and then rose to 0.176 in 2023, so the decline was not "
                   "persistent. -15.4% compares 2010 (0.208) with 2023 (0.176) (appendix Table S20)."))
    # 5 methods causal wording
    doc = edit(doc, "", "allowing us to judge which factor contributed to changes.", "",
               "to describe how changes in each distribution relate to the observed trend.", c(
                   "The scenarios are descriptive and non-additive, so they cannot identify which factor caused the "
                   "change (appendix section 17). Wording aligned with the appendix and the revised Figure 4c paragraph."))
    # 6 actively
    cid = c("'Actively' implies intent, which publication shares cannot show (the same reasoning as the earlier comment "
            "on the Figure 4c paragraph). The finding itself holds: with burden fixed at 2010, changes in research "
            "alone raised divergence by 34% (appendix Table S20).")
    doc = edit(doc, "", "actively", "", "", cid)
    doc = edit(doc, "", " ", "shifting to more closely", "")
    # 7 chronic respiratory
    doc = edit(doc, "", "they are diseases related to maternal and neonatal health and chronic respiratory diseases", "",
               "the closest group is maternal and neonatal disorders", c(
                   "In UMICs/HICs the chronic respiratory ratio is 0.84, outside the 0.9-1.1 band the appendix treats as "
                   "close to proportional (section 17.5), and the Research in context panel says chronic respiratory "
                   "disease is under-evaluated across settings. Maternal and neonatal disorders are 0.93."))
    # 8 equation definition
    doc = edit(doc, "", "_", "c,t", "", c("Subscript typed as '_c,t'; made consistent with p c,t."))
    doc = edit(doc, " denote the shares of global DALYs and ", "economic evaluations", " for cause ",
               "evaluation–cause links (an evaluation coded to several causes gives one link to each)", c(
                   "q is the share of evaluation-cause links, not of evaluations, as defined in appendix section 17 "
                   "(an evaluation coded to several causes counts once for each)."))
    # 9 Schmallenbach method clause
    doc = edit(doc, "", "following Schmallenbach and colleagues methods (SMA 17).", "",
               "following the method of Schmallenbach and colleagues, applied to GBD point estimates rather than "
               "simulated DALY draws (SMA 17).", c(
                   "Possessive fixed, and one method difference stated: Schmallenbach et al. plot the mean KLD over "
                   "simulated DALY draws, while we use GBD point estimates. The formula, direction (DALY shares relative "
                   "to research shares) and counting are the same (methods/figure4_schmallenbach_method_check_v1.md)."))
    # 10 Figure 4 note: base, definition of annual values, scenario caveat
    anchor = doc.find(esc("Each pair of dots shows one cause. Its average"))
    note = doc.rfind(">Note: </w:t></w:r>", 0, anchor)
    assert note > 0 and anchor - note < 600
    at = note + len(">Note: </w:t></w:r>")
    rpr16 = ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
             '<w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>')
    cid = c("Brings the Figure 4 note in line with the Figure S2 note: states the base (economic evaluations only) and "
            "that 4c shows scenarios, not an additive split.")
    ins = (f'<w:ins w:id="{nid()}" w:author="{AUTHOR}" w:date="{DATE}">'
           + run(rpr16, "Base: 46,261 economic evaluations; standalone reviews excluded. ") + "</w:ins>")
    doc = doc[:at] + wrap(ins, cid) + doc[at:]
    doc = edit(doc, "over the 22 causes; one link per study per cause; ", "annual;", " 0 = research shares",
               UNSMOOTHED_NOTE, c(WHY_UNSMOOTHED))
    doc = edit(doc, "2,884 (2023).", "", " Weighted mean", " 4c shows KLD scenarios, not an additive split.", cid)
    # 11 grammar
    doc = edit(doc, "our study also ", "assess", " whether", "assesses", c("Grammar: 'assesses'."))
    p.write_text(doc, encoding="utf-8")


def appendix(d):
    p = d / "word" / "document.xml"
    doc = p.read_text(encoding="utf-8")
    c = lambda t: comment(d, t)
    # unsmoothed, S2 note
    doc = edit(doc, "one link per study per cause; ", "annual, unsmoothed;", " 0 = research", UNSMOOTHED_NOTE,
               c(WHY_UNSMOOTHED))
    # unsmoothed, methods text
    doc = edit(doc, "", "therefore the main values are unsmoothed.", "",
               "so the main values use the observed shares directly, without pseudo-counts; add-one smoothing is "
               "reported as a sensitivity analysis (Table S21).", c(
                   "States what 'unsmoothed' means and why it is the appropriate main specification: pseudo-counts are "
                   "needed only to avoid an infinite KLD when a cause has no research, which never happened here; the "
                   "add-one version is in Table S21 and gives the same conclusions."))
    # unsmoothed, Table S21 row
    doc = edit(doc, "settings only, ", "unsmoothed", "", "observed shares (no pseudo-counts)", c(
        "Row label made explicit: within the low- and lower-middle-income pool some causes have no research in some "
        "years (50 cause-years for 22 causes), so the KLD from observed shares is infinite; the next row adds pseudo-counts."))
    # 12 minus signs in text
    cid = c("Typographic minus signs (−) for consistency with the rest of the appendix (e.g. −11.5%). No values changed.")
    doc = edit(doc, "(", "-15.4%; -13.3%", "", "−15.4%; −13.3%", cid)
    doc = edit(doc, "", "(-26.3%)", "", "(−26.3%)")
    doc = edit(doc, "", "(-38.2%)", "", "(−38.2%)")
    # 12 minus signs in Table S21 cells
    i = doc.find("Table S21: Change in KLD")
    first = True
    while True:
        j = doc.find("</w:tbl>", i)
        m = re.search(r"<w:t(?:\s[^>]*)?>(-\d+\.\d%)</w:t>", doc[i:j])
        if not m:
            break
        val = m.group(1)
        cid = c("Typographic minus signs in Table S21, consistent with the linear-trend row. No values changed.") if first else None
        first = False
        doc = edit(doc, "", val, "", "−" + val[1:], cid, start=i + m.start(), end=i + m.end())
    p.write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    check_numbers()
    appendix(Path(sys.argv[1]))
    manuscript(Path(sys.argv[2]))
    print("edited; zip to DEC-6-Manuscript/*-schmallenbach-v2.docx")
