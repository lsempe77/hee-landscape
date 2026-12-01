"""Apply tracked changes and comments to an unpacked .docx (word/document.xml), by visible text.

Used by update_manuscript_v3b.py (1 Dec 2026). An edit names a paragraph by a unique piece of its visible text
(deleted text ignored) and replaces `old` with `new` inside it as a tracked deletion + insertion; `old` may span
runs and may sit inside an earlier tracked insertion (which is split around the edit so the markup stays valid).
`new` with empty `old` inserts after `after`. A comment is anchored on `anchor` text with comment.py from the
docx skill (passed in as `comment_cmd`).
"""
import copy
import datetime
import re
import subprocess

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


class Doc:
    def __init__(self, path, author, date=None):
        self.path = path
        self.tree = etree.parse(path)
        self.root = self.tree.getroot()
        self.author = author
        self.date = date or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ids = [int(e.get(q("id"))) for e in self.root.iter() if e.get(q("id"), "").isdigit()]
        self.next_id = max(ids + [0]) + 1000
        self.log = []

    def _id(self):
        self.next_id += 1
        return str(self.next_id)

    # ---- visible text -------------------------------------------------------------------------
    def _runs(self, p):
        """Runs belonging to paragraph p itself (not nested paragraphs), excluding deleted ones."""
        out = []
        for r in p.iter(q("r")):
            anc = r.getparent()
            ok = True
            while anc is not p:
                if anc.tag in (q("del"), q("p")) or anc.tag == q("moveFrom"):
                    ok = False
                    break
                anc = anc.getparent()
            if ok:
                out.append(r)
        return out

    def _chars(self, p):
        """List of (run, t_element, offset) per visible character, and the text."""
        chars, text = [], []
        for r in self._runs(p):
            for t in r:
                if t.tag == q("t"):
                    for i, ch in enumerate(t.text or ""):
                        chars.append((r, t, i))
                        text.append(ch)
                elif t.tag == q("tab"):
                    chars.append((r, t, 0))
                    text.append("\t")
        return chars, "".join(text).replace("\xa0", " ")  # match no-break spaces as spaces (same length)

    def paragraphs(self):
        return list(self.root.iter(q("p")))

    def cell_p(self, header, row_label, col):
        """First paragraph of a table cell: the table whose first cell reads `header`, row starting `row_label`."""
        for tbl in self.root.iter(q("tbl")):
            rows = tbl.findall(q("tr"))
            cell_text = lambda tc: "".join(self._chars(p)[1] for p in tc.iter(q("p")))
            if not rows or cell_text(rows[0].findall(q("tc"))[0]).strip() != header:
                continue
            for tr in rows:
                tcs = tr.findall(q("tc"))
                if cell_text(tcs[0]).strip() == row_label:
                    return next(tcs[col].iter(q("p")))
        raise ValueError(f"no cell {header!r} / {row_label!r} / {col}")

    def text(self, p):
        return self._chars(p)[1]

    def find_p(self, ctx):
        if not isinstance(ctx, str):
            return ctx
        hits = [p for p in self.paragraphs() if ctx in self._chars(p)[1]]
        if len(hits) != 1:
            raise ValueError(f"{len(hits)} paragraphs contain {ctx!r}")
        return hits[0]

    # ---- run splitting ------------------------------------------------------------------------
    def _split(self, r, t, off):
        """Split run r before character `off` of its child t; return the right-hand run (inserted after r)."""
        r2 = copy.deepcopy(r)
        kids, kids2 = list(r), list(r2)
        i = kids.index(t)
        # left run: keep children up to t, t text truncated
        for c in kids[i + 1:]:
            r.remove(c)
        t.text = (t.text or "")[:off]
        t.set(XML_SPACE, "preserve")
        # right run: drop content children before t, t2 text from off
        t2 = kids2[i]
        for c in kids2[:i]:
            if c.tag != q("rPr"):
                r2.remove(c)
        t2.text = (t2.text or "")[off:]
        t2.set(XML_SPACE, "preserve")
        r.addnext(r2)
        if t.text == "" and t.tag == q("t"):
            r.remove(t)
        return r2

    def _isolate(self, p, start, end):
        """Return the runs that hold exactly visible chars [start, end) of p."""
        chars, _ = self._chars(p)
        r, t, off = chars[start]
        if off:
            self._split(r, t, off)
        chars, _ = self._chars(p)
        if end < len(chars):
            r, t, off = chars[end]
            if off:
                self._split(r, t, off)
            elif t.tag == q("t") and list(r).index(t) > (1 if r.find(q("rPr")) is not None else 0):
                self._split(r, t, 0)
        chars, _ = self._chars(p)
        runs = []
        for r, _, _ in chars[start:end]:
            if r not in runs:
                runs.append(r)
        return runs

    def _unwrap_ins(self, runs):
        """If the runs sit inside an earlier w:ins, split that w:ins so the runs get their own copy of it."""
        par = runs[0].getparent()
        if any(r.getparent() is not par for r in runs):
            raise ValueError("edit spans different parents")
        if par.tag != q("ins"):
            return par, None
        kids = list(par)
        i0, i1 = kids.index(runs[0]), kids.index(runs[-1])
        before, mid, after = kids[:i0], kids[i0:i1 + 1], kids[i1 + 1:]
        wrap_mid = copy.deepcopy(par)
        for c in list(wrap_mid):
            wrap_mid.remove(c)
        for c in mid:
            wrap_mid.append(c)
        par.addnext(wrap_mid)
        if after:
            wrap_after = copy.deepcopy(wrap_mid)
            for c in list(wrap_after):
                wrap_after.remove(c)
            for c in after:
                wrap_after.append(c)
            wrap_mid.addnext(wrap_after)
        if not before:
            par.getparent().remove(par)
        return wrap_mid, wrap_mid

    def _ins_run(self, like, text):
        r = etree.Element(q("r"))
        rpr = like.find(q("rPr")) if like is not None else None
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        t = etree.SubElement(r, q("t"))
        t.text = text
        t.set(XML_SPACE, "preserve")
        ins = etree.Element(q("ins"), {q("id"): self._id(), q("author"): self.author, q("date"): self.date})
        ins.append(r)
        return ins

    # ---- public -------------------------------------------------------------------------------
    def replace(self, ctx, old, new, nth=None):
        p = self.find_p(ctx)
        _, text = self._chars(p)
        starts = [m.start() for m in re.finditer(re.escape(old), text)]
        if not starts:
            raise ValueError(f"{old!r} not in paragraph {ctx!r}")
        if len(starts) > 1 and nth is None:
            raise ValueError(f"{old!r} occurs {len(starts)} times in paragraph {ctx!r}; give a longer old")
        s = starts[nth or 0]
        runs = self._isolate(p, s, s + len(old))
        holder, wrapper = self._unwrap_ins(runs)
        d = etree.Element(q("del"), {q("id"): self._id(), q("author"): self.author, q("date"): self.date})
        runs[0].addprevious(d)
        for r in runs:
            for t in r.findall(q("t")):
                t.tag = q("delText")
            d.append(r)
        if new:
            ins = self._ins_run(runs[0], new)
            (wrapper if wrapper is not None else d).addnext(ins)
        self.log.append(("replace", old, new))

    def insert_after(self, ctx, after, new):
        p = self.find_p(ctx)
        _, text = self._chars(p)
        if text.count(after) != 1:
            raise ValueError(f"{after!r} occurs {text.count(after)} times")
        e = text.index(after) + len(after)
        chars, _ = self._chars(p)
        if e < len(chars):
            r, t, off = chars[e]
            if off:
                self._split(r, t, off)
        chars, _ = self._chars(p)
        last = chars[e - 1][0]
        anchor = last.getparent() if last.getparent().tag == q("ins") else last
        anchor.addnext(self._ins_run(last, new))
        self.log.append(("insert", after, new))

    def comment(self, unpacked, comment_cmd, ctx, anchor, text):
        out = subprocess.run(comment_cmd + [unpacked, text, "--author", self.author, "--initials", "CV"],
                             capture_output=True, text=True, check=True).stdout
        cid = re.search(r'w:id="(\d+)"', out).group(1)
        p = self.find_p(ctx)
        _, t = self._chars(p)
        s = t.index(anchor)
        runs = self._isolate(p, s, s + len(anchor))
        first = runs[0].getparent() if runs[0].getparent().tag == q("ins") else runs[0]
        last = runs[-1].getparent() if runs[-1].getparent().tag == q("ins") else runs[-1]
        first.addprevious(etree.Element(q("commentRangeStart"), {q("id"): cid}))
        end = etree.Element(q("commentRangeEnd"), {q("id"): cid})
        last.addnext(end)
        ref = etree.fromstring(f'<w:r xmlns:w="{W}"><w:rPr><w:rStyle w:val="CommentReference"/></w:rPr>'
                               f'<w:commentReference w:id="{cid}"/></w:r>')
        end.addnext(ref)
        self.log.append(("comment", anchor, text))

    def reload(self):
        self.tree = etree.parse(self.path)
        self.root = self.tree.getroot()

    def save(self):
        self.tree.write(self.path, xml_declaration=True, encoding="UTF-8", standalone=True)
