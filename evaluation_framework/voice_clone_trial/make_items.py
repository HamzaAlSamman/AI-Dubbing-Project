"""Pick the trial cues: 40 main (>= 10 letters) and 10 short (<= 9), calibration lectures only.
Cues whose spoken text changed in v3 are excluded, so khaled's existing clips have the same text."""
import json, glob, random, re, sys
SRC, OUT = sys.argv[1], sys.argv[2]
rng = random.Random(20261226); out = []
for lec in ["PHY02", "MAT06", "CS03", "CHE02", "ENG01"]:
    path = glob.glob(f"{SRC}/{lec}*dub_script.json")[0]
    pool = {"main": [], "short": []}
    for c in json.load(open(path, encoding="utf-8"))["cues"]:
        if c["v3"]["spoken_changed"]: continue
        t = c["final"]["spoken_ar"]; n = len(re.findall("[\u0621-\u064a]", t))
        if n: pool["short" if n <= 9 else "main"].append(dict(lecture=lec, id=c["id"], letters=n, slot_ms=c["slot_ms"], text=t))
    for g, k in (("main", 8), ("short", 2)):
        for x in rng.sample(pool[g], min(k, len(pool[g]))): out.append(dict(x, group=g))
rng.shuffle(out)
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), sum(x["group"] == "short" for x in out), sum(x["letters"] for x in out))
