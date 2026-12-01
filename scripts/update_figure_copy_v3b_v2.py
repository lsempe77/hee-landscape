"""v2 (1 Dec 2026, after the sense-check R2 fix: 56,373 -> 56,349): the base commit is an argument (BASE_COMMIT env,
default 927ab90). One-off (1 Dec 2026): carry the v3b numbers into the hand-written figure texts in docs/data/figure_copy.json.

For each figure whose builder caption (docs/data/figure_updates.json) changed between the v3 build (commit e5a1b35)
and the v3b build, pair the old and new builder numbers by position, and replace an old number in that figure's
hand-written text only when it maps to one new number. Builder captions in the content.json gallery are paired the same way. Extra pairs (EXTRA) are numbers checked by hand.
Prints what it changed and what it left. methods/sense_check_v3b.md.
"""
import json, re, subprocess, sys
ROOT = __file__.rsplit("scripts", 1)[0]
F = ROOT + "docs/data/figure_copy.json"
num = re.compile(r"\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?%?")
old = lambda f: json.loads(subprocess.run(["git", "show", __import__("os").environ.get("BASE_COMMIT", "927ab90") + ":" + f], capture_output=True, text=True,
                                          encoding="utf-8", cwd=ROOT).stdout)
u0, u1 = old("docs/data/figure_updates.json"), json.load(open(ROOT + "docs/data/figure_updates.json", encoding="utf-8"))
c = json.load(open(F, encoding="utf-8"))
# builders that write their captions into the content.json gallery (authorship, evaluation types, ...)
gal = lambda cj: {f["file"]: {"caption": f.get("caption")} for g in cj["gallery"] for f in g["figs"]}
g0, g1 = gal(old("docs/data/content.json")), gal(json.load(open(ROOT + "docs/data/content.json", encoding="utf-8")))
for k in g1:
    if k in g0 and g0[k] != g1[k] and k not in u1:
        u0[k], u1[k] = g0[k], g1[k]
EXTRA = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}

def swap(obj, mp):
    if isinstance(obj, str):
        return re.sub(r"(?<![\d.,])(" + "|".join(map(re.escape, sorted(mp, key=len, reverse=True))) + r")(?![\d,]|\.\d)",
                      lambda m: mp[m.group(1)], obj) if mp else obj
    if isinstance(obj, dict): return {k: swap(v, mp) for k, v in obj.items()}
    if isinstance(obj, list): return [swap(v, mp) for v in obj]
    return obj

for k in c:
    mp = {}
    if k in u0 and k in u1 and u0[k] != u1[k]:
        a = num.findall(json.dumps(u0[k], ensure_ascii=False)); b = num.findall(json.dumps(u1[k], ensure_ascii=False))
        if len(a) == len(b):
            for x in set(a):
                ys = {y for xx, y in zip(a, b) if xx == x}
                if len(ys) == 1 and x not in ys: mp[x] = ys.pop()
    mp.update(EXTRA.get(k, {}))
    if mp:
        new = swap(c[k], mp)
        if new != c[k]:
            print(k, {x: y for x, y in mp.items() if x in json.dumps(c[k], ensure_ascii=False)})
            c[k] = new
open(F, "w", encoding="utf-8").write(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
