"""Phase 1: build and freeze AED_Bench_test_v1 (EXPERIMENT_PLAN.md §2.1).

Runs on the project owner's machine (needs network access to the source and ffprobe).
It never edits an existing file: it writes into a new folder and refuses to overwrite a frozen
manifest.

Input: a candidates CSV (see test_set_candidates_TEMPLATE.csv) filled by a person, one row per
lecture, with the licence copied from the source page. Rows are checked BEFORE any download:
  * required fields present; licence non-empty
  * no overlap with development data: course code or speaker listed in --exclude (AED_Bench,
    UNSEEN_lectures_v1, S05 tracks) -> row rejected, with the reason
  * coverage rules of the plan (>= 3 domains, both speaker genders) reported
Download: HTTP with resume (Range) and up to 4 attempts; if the row gives an md5 (archive.org
metadata), it must match, otherwise the file is rejected (the UNSEEN_lectures_v1 build lost 3 of
4 files to silent truncation; see its DATASET_CARD §7).
Then: sha256, ffprobe duration and streams, deterministic stratified split into calibration
(default 5) and test, and a frozen manifest with the freeze time and tool versions.

Usage
  py -I build_test_set.py check  candidates.csv --exclude exclude.csv
  py -I build_test_set.py build  candidates.csv --exclude exclude.csv --out DIR [--n-calib 5]
"""
from __future__ import annotations

import argparse, csv, hashlib, json, os, subprocess, sys, time, urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = ["id", "domain", "course", "speaker", "speaker_gender", "url", "source_page", "license"]
SEED = 20261221


def read_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def norm(s):
    return " ".join(str(s or "").lower().replace(".", "").split())


def course_root(s):
    """'8.01SC' and '8.01' share the root '8.01': same course family counts as seen."""
    import re
    m = re.match(r"\s*(\d+\.\d+)", str(s or ""))
    return m.group(1) if m else norm(s)


def check(rows, exclude):
    ex_course = {course_root(r["course"]) for r in exclude if r.get("course")}
    ex_speaker = {norm(r["speaker"]) for r in exclude if r.get("speaker")}
    ok, rejected, seen = [], [], set()
    for r in rows:
        why = [f"missing {k}" for k in REQUIRED if not str(r.get(k, "")).strip()]
        if r.get("id") in seen:
            why.append("duplicate id")
        if course_root(r.get("course")) in ex_course:
            why.append("course (family) used in development")
        if norm(r.get("speaker")) in ex_speaker:
            why.append("speaker used in development")
        seen.add(r.get("id"))
        (rejected if why else ok).append({**r, "reject_reasons": why})
    dom = Counter(r["domain"] for r in ok)
    gen = Counter(r["speaker_gender"] for r in ok)
    cover = {"n_ok": len(ok), "n_rejected": len(rejected), "domains": dict(dom), "genders": dict(gen),
             "rule_20_30_lectures": 20 <= len(ok) <= 30, "rule_ge_3_domains": len(dom) >= 3,
             "rule_both_genders": len(gen) >= 2,
             "rule_ge_3_music": sum(str(r.get("has_music", "")).lower() in ("1", "yes", "true") for r in ok) >= 3,
             "rule_ge_2_two_speakers": sum(str(r.get("n_speakers", "1")).strip() not in ("", "1") for r in ok) >= 2}
    return ok, rejected, cover


def download(url, dest, md5=None, attempts=4):
    dest = Path(dest); tmp = dest.with_suffix(dest.suffix + ".part")
    for a in range(1, attempts + 1):
        try:
            have = tmp.stat().st_size if tmp.exists() else 0
            req = urllib.request.Request(url, headers={"Range": f"bytes={have}-"} if have else {})
            with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "ab" if have else "wb") as f:
                if have and resp.status != 206:  # server ignored Range: restart
                    f.seek(0); f.truncate()
                while True:
                    b = resp.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            h = hashlib.md5(); s = hashlib.sha256()
            with open(tmp, "rb") as f:
                for b in iter(lambda: f.read(1 << 20), b""):
                    h.update(b); s.update(b)
            if md5 and h.hexdigest() != md5.lower():
                raise IOError(f"md5 mismatch {h.hexdigest()} != {md5}")
            tmp.rename(dest)
            return {"attempts": a, "md5": h.hexdigest(), "sha256": s.hexdigest(), "bytes": dest.stat().st_size,
                    "md5_checked": bool(md5)}
        except Exception as e:  # noqa: BLE001  (report every failure, retry with backoff)
            err = str(e)
            time.sleep(2 ** a)
    return {"attempts": attempts, "error": err}


def ffprobe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)],
                       capture_output=True, text=True)
    if r.returncode:
        return {"error": r.stderr.strip()[:500]}
    j = json.loads(r.stdout)
    return {"duration_s": float(j["format"].get("duration", 0)),
            "streams": [(s.get("codec_type"), s.get("codec_name")) for s in j["streams"]]}


def split(rows, n_calib, seed=SEED):
    """Calibration takes round-robin one lecture per domain (domains and members shuffled with the
    seed) until n_calib; everything else is test. Deterministic."""
    import random
    rnd = random.Random(seed)
    by = defaultdict(list)
    for r in sorted(rows, key=lambda r: r["id"]):
        by[r["domain"]].append(r["id"])
    doms = sorted(by); rnd.shuffle(doms)
    for d in doms:
        rnd.shuffle(by[d])
    calib = []
    while len(calib) < n_calib and any(by[d] for d in doms):
        for d in doms:
            if by[d] and len(calib) < n_calib and len(by[d]) > 1:  # keep >= 1 per domain in test
                calib.append(by[d].pop())
        if all(len(by[d]) <= 1 for d in doms):
            break
    return {r["id"]: ("calibration" if r["id"] in calib else "test") for r in rows}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["check", "build"]); p.add_argument("candidates")
    p.add_argument("--exclude", required=True); p.add_argument("--out"); p.add_argument("--n-calib", type=int, default=5)
    a = p.parse_args(argv)
    ok, rejected, cover = check(read_csv(a.candidates), read_csv(a.exclude))
    print(json.dumps({"coverage": cover, "rejected": [(r.get("id"), r["reject_reasons"]) for r in rejected]},
                     ensure_ascii=False, indent=1))
    if a.cmd == "check":
        return 0
    out = Path(a.out); man = out / "manifest.json"
    if man.exists():
        sys.exit(f"{man} exists: a frozen set is never rebuilt in place")
    (out / "videos").mkdir(parents=True, exist_ok=True)
    items = []
    for r in ok:
        ext = Path(r["url"].split("?")[0]).suffix or ".mp4"
        d = download(r["url"], out / "videos" / f"{r['id']}{ext}", r.get("md5") or None)
        pr = ffprobe(out / "videos" / f"{r['id']}{ext}") if "error" not in d else {}
        items.append({**{k: r.get(k) for k in r if k != "reject_reasons"}, "file": f"videos/{r['id']}{ext}",
                      "download": d, "probe": pr, "valid": "error" not in d and "error" not in pr})
    valid = [i for i in items if i["valid"]]
    sp = split(valid, a.n_calib)
    for i in items:
        i["split"] = sp.get(i["id"], "excluded")
    ver = subprocess.run(["ffprobe", "-version"], capture_output=True, text=True).stdout.splitlines()[:1]
    man.write_text(json.dumps({"name": "AED_Bench_test_v1", "frozen_utc": datetime.now(timezone.utc).isoformat(),
                               "seed": SEED, "ffprobe": ver, "python": sys.version.split()[0],
                               "coverage_rules": cover, "rejected_candidates": [(r.get("id"), r["reject_reasons"]) for r in rejected],
                               "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    os.chmod(man, 0o444)
    print(f"frozen: {man}  valid {len(valid)}/{len(items)}  split {Counter(sp.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
