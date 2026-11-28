"""Score ONE new WMT24++ (speech, en->ar_SA) system on CPU, next to the systems already scored.

Used when no GPU is free. Same metrics and code as score_reference.py (chrF++, BLEU, MetricX-24 hybrid
large with reference, length, duration fit). The earlier systems are NOT rescored: their per-segment
MetricX comes from results/wmt24pp_speech_gemini/reference.json (ev_20261124T183252Z, Kaggle T4).
Consistency: CHECK_N segments of an earlier system are rescored here on CPU and compared with their
stored scores, so the two runs can be put side by side.
Outputs in /kaggle/working/evaluations/<eval_id>/: reference.json, paired_metricx.json,
consistency_check.json, summary.md."""
import glob
import json
import os
import random
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

NEW = ('claude_haiku55', 'anthropic__claude-haiku-5-5__isometric_v1.jsonl')
CHECK = ('hy_mt2_7b', 'tencent_Hy-MT2-7B__hy_mt2_g1s0.jsonl')
CHECK_N = 10
BRANCH = os.environ.get('BENCH_BRANCH', 'wmt24pp-haiku')

WORK, REPO = Path('/kaggle/working'), Path('/kaggle/working/repo')
if not REPO.exists():
    subprocess.run(['git', 'clone', '-q', '-b', BRANCH,
                    'https://github.com/HamzaAlSamman/AI-Dubbing-Project.git', str(REPO)], check=True)
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'sacrebleu', 'sentencepiece', 'num2words'], check=True)
commit = subprocess.run(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
print('repo', BRANCH, commit, flush=True)
DATA = WORK / 'en-ar_SA.jsonl'
if not DATA.exists():
    urllib.request.urlretrieve('https://huggingface.co/datasets/google/wmt24pp/resolve/main/en-ar_SA.jsonl', DATA)
sys.path.insert(0, str(REPO / 'translation'))
from dubbing_translation.benchmark import load_wmt24pp, run_reference  # noqa: E402
from dubbing_translation.evaluate import Evaluation  # noqa: E402
from dubbing_translation.io import load_config  # noqa: E402
from dubbing_translation.scoring import MetricXRef  # noqa: E402

CFG = load_config()
rows = [json.loads(line) for line in DATA.read_text(encoding='utf-8').splitlines() if line.strip()]
items = load_wmt24pp(rows, domains=('speech',))
ids = {i['unit_id'] for i in items}


def load(fname):
    path = next(Path(p) for p in glob.glob(f'/kaggle/input/**/{fname}', recursive=True))
    out = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.strip():
            rec = json.loads(line)
            if rec['items'] and rec['unit_id'] in ids:
                out[rec['unit_id']] = rec['items'][0]['text']
    return out


new = load(NEW[1])
check_ids = sorted(ids)[:CHECK_N]
check_sys = {u: t for u, t in load(CHECK[1]).items() if u in check_ids}
print(NEW[0], len(new), 'of', len(items), '| check', CHECK[0], len(check_sys), flush=True)

ref_metric = MetricXRef(CFG['models']['qe'])
device = str(ref_metric.device)
print('MetricX device:', device, flush=True)
ev = Evaluation(WORK, items, CFG, label='wmt24pp_speech_haiku_cpu', repo_dir=str(REPO), qe_name=ref_metric.name)
t0 = time.time()
summary = run_reference(ev, items, {NEW[0]: new, CHECK[0] + '_check': check_sys},
                        rate=CFG['voice']['letters_per_second'], ref_scorer=ref_metric,
                        provenance={NEW[0]: NEW[1][:-6], CHECK[0] + '_check': CHECK[1][:-6]},
                        test_set='wmt24pp_en-ar_SA_speech_original_target')
ref_metric.close()
print('scored in', round(time.time() - t0), 's', flush=True)

ref = json.loads((ev.dir / 'reference.json').read_text(encoding='utf-8'))
mx = {}
for r in ref['rows']:
    if r.get('metricx_ref') is not None:
        mx.setdefault(r['system'], {})[r['unit_id']] = r['metricx_ref']
old_path = REPO / 'translation' / 'results' / 'wmt24pp_speech_gemini' / 'reference.json'
for r in json.loads(old_path.read_text(encoding='utf-8'))['rows']:
    if r.get('metricx_ref') is not None and r['system'] != NEW[0]:
        mx.setdefault(r['system'], {})[r['unit_id']] = r['metricx_ref']

stored = mx[CHECK[0]]
diffs = [abs(v - stored[u]) for u, v in mx.get(CHECK[0] + '_check', {}).items() if u in stored]
check = {'system': CHECK[0], 'segments': len(diffs), 'device': device, 'repo_commit': commit,
         'max_abs_diff': round(max(diffs), 4) if diffs else None,
         'mean_abs_diff': round(sum(diffs) / len(diffs), 5) if diffs else None}
(ev.dir / 'consistency_check.json').write_text(json.dumps(check, indent=1), encoding='utf-8')
print('consistency (CPU now vs T4 earlier):', check, flush=True)


def paired(a, b, n_boot=2000, seed=0):
    common = sorted(set(mx[a]) & set(mx[b]))
    d = [mx[b][u] - mx[a][u] for u in common]            # > 0: a is better (lower MetricX)
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(n_boot))
    return {'mean_diff_b_minus_a': round(sum(d) / len(d), 3),
            'ci95': [round(means[int(0.025 * n_boot)], 3), round(means[int(0.975 * n_boot) - 1], 3)],
            'a_better_by_0.5': sum(x > 0.5 for x in d), 'b_better_by_0.5': sum(x < -0.5 for x in d),
            'within_0.5': sum(abs(x) <= 0.5 for x in d), 'n': len(d)}


others = [s for s in mx if s not in (NEW[0], CHECK[0] + '_check')]
pairs = {f'{NEW[0]}_vs_{b}': paired(NEW[0], b) for b in others}
(ev.dir / 'paired_metricx.json').write_text(json.dumps(
    {'metric': ref_metric.name + ' (lower is better)', 'bootstrap': 2000, 'seed': 0, 'pairs': pairs,
     'earlier_scores_from': 'results/wmt24pp_speech_gemini/reference.json'}, ensure_ascii=False, indent=1),
    encoding='utf-8')
cols = ['units', 'chrf_pp', 'bleu', 'metricx_ref_mean', 'len_ratio_ref_median', 'lc10_pct',
        'fits_or_speedup_pct', 'too_long_pct', 'too_short_pct']
lines = ['| system | ' + ' | '.join(cols) + ' |', '|' + '---|' * (len(cols) + 1)]
for n, s in summary.items():
    lines.append(f'| {n} | ' + ' | '.join(str(s.get(c, '')) for c in cols) + ' |')
(ev.dir / 'summary.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines))
print(json.dumps(pairs, indent=1))
print('EVAL_DIR', ev.dir)
