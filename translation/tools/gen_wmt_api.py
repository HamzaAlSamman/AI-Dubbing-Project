"""Generate WMT24++ (speech, en->ar_SA) translations with a paid Claude model, under a hard spending cap.

Same generator and prompt as the Gemini rows of the benchmark (IsometricLLM, isometric_v1), so the systems
are compared on equal terms. Output: <out>/<generator name>.jsonl (resumable cache, the format that
kaggle/wmt24pp_scoring/score_reference.py reads) and <out>/spend_<model>.json (the spending ledger).

The cap holds across runs: the ledger keeps what was spent, and every request is checked BEFORE it is sent
against its worst case (whole max_tokens as output). When the next request could pass the cap, the run stops;
finished segments stay cached.

usage:
  python tools/gen_wmt_api.py <wmt en-ar_SA.jsonl> <out dir> [--model claude-haiku-5-5] [--cap-usd 2]
                              [--limit N] [--estimate]
  --limit N   only the first N segments (calibration run: check the real cost per segment first)
  --estimate  print the worst-case cost of the run and exit; sends nothing

The key is read from ANTHROPIC_API_KEY, or from the Windows user environment; it is never printed.
Public data only: WMT24++ is Apache-2.0. Do not point this script at lecture transcripts."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

TR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TR))
from dubbing_translation.benchmark import as_tasks, generate_cached, load_wmt24pp  # noqa: E402
from dubbing_translation.generators import IsometricLLM, LLMClient, SpendBudget  # noqa: E402
from dubbing_translation.io import load_config  # noqa: E402
from dubbing_translation.prompts import ISOMETRIC_SYSTEM  # noqa: E402


def load_key():
    if os.environ.get('ANTHROPIC_API_KEY') or os.name != 'nt':
        return bool(os.environ.get('ANTHROPIC_API_KEY'))
    key = subprocess.run(['powershell', '-NoProfile', '-Command',
                          "[Environment]::GetEnvironmentVariable('ANTHROPIC_API_KEY','User')"],
                         capture_output=True, text=True).stdout.strip()
    if key:
        os.environ['ANTHROPIC_API_KEY'] = key
    return bool(key)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('data', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--model', default='claude-haiku-5-5')
    ap.add_argument('--cap-usd', type=float, default=2.0)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--effort', default='low')
    # thinking counts toward max_tokens: 4000 cut 2 of 111 answers before the JSON ended (stop: max_tokens)
    ap.add_argument('--max-tokens', type=int, default=8000)
    ap.add_argument('--estimate', action='store_true')
    a = ap.parse_args(argv)

    cfg = load_config()
    rows = [json.loads(l) for l in a.data.read_text(encoding='utf-8').splitlines() if l.strip()]
    items = load_wmt24pp(rows, domains=('speech',))
    if a.limit:
        items = items[:a.limit]
    tasks = as_tasks(items)
    spend = SpendBudget(a.cap_usd, a.out / f'spend_{a.model}.json')
    client = LLMClient('anthropic', a.model, min_interval_s=1.0, spend=spend, effort=a.effort, max_tokens=a.max_tokens,
                       timeout_s=cfg['models'].get('llm_timeout_s', 180))
    gen = IsometricLLM(client)

    done = set()
    cache = a.out / f'{gen.name}.jsonl'
    if cache.exists():
        done = {json.loads(l)['unit_id'] for l in cache.read_text(encoding='utf-8').splitlines() if l.strip()}
    todo = [t for t in tasks if t['unit_id'] not in done]
    worst = sum(client.worst_case_usd(ISOMETRIC_SYSTEM, t['source_text'] + ' ' * 400) for t in todo)
    print(f'{gen.name}: {len(todo)} of {len(tasks)} segments to generate | worst case ${worst:.3f} '
          f'(all of max_tokens as output) | spent so far ${spend.spent:.4f} of ${a.cap_usd:.2f}', flush=True)
    if a.estimate:
        return 0
    if not load_key():
        print('ANTHROPIC_API_KEY is not set (environment or Windows user environment)', flush=True)
        return 2
    report = {}
    out = generate_cached(gen, tasks, a.out, rate=cfg['voice']['letters_per_second'], budget_cfg=cfg['budget'],
                          log=lambda s: print(s, flush=True), report=report)
    d = spend.data
    print(f'DONE {gen.name}: {len(out)} of {len(tasks)} segments | {d["requests"]} requests | '
          f'{d["input_tokens"]} in / {d["output_tokens"]} out tokens | spent ${d["spent_usd"]:.4f} '
          f'of ${a.cap_usd:.2f} | deferred {len(report.get("deferred", []))}', flush=True)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as exc:                          # the cap and quota stops are expected outcomes
        print(f'STOPPED: {type(exc).__name__}: {exc}', flush=True)
        sys.exit(1)
