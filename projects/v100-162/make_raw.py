#!/usr/bin/env python3
"""Build the publishable raw artefact for V100-162 (English keys only)."""
import json
from pathlib import Path

res_p = Path('/srv/media/night/v100_162_results.jsonl')
sum_p = Path('/srv/media/night/v100_162_summary.json')
out_p = Path('/srv/media/night/v100_162_raw.json')

rows = [json.loads(l) for l in res_p.read_text(encoding='utf-8').splitlines() if l.strip()]
summary = json.loads(sum_p.read_text(encoding='utf-8'))

entries = []
for r in rows:
    entries.append({
        'task_id': r.get('task_id'),
        'generated_tests_total': r.get('tests_total'),
        'generated_tests_kept': r.get('tests_kept'),
        'generated_tests_dropped': r.get('tests_dropped', 0),
        'repair_rounds': r.get('repair_rounds', 0),
        'generated_tests_pass_on_original': r.get('strict_rc') == 0,
        'finish_reason': r.get('finish'),
        'generated_tokens': r.get('gen_tokens'),
        'gen_mutants': r.get('gen_mut'),
        'ref_mutants': r.get('ref_mut'),
        'gen_mutation_score': r.get('gen_score'),
        'ref_mutation_score': r.get('ref_score'),
        'gen_coverage_pct': r.get('gen_cov_pct'),
        'ref_coverage_pct': r.get('ref_cov_pct'),
        'error': r.get('error'),
        'seconds': r.get('sec'),
    })

doc = {
    'card': 'V100-162',
    'title': 'Mutation gate for generated tests: 200 MBPP modules under mutmut',
    'environment': {
        'gpu': 'Tesla V100-SXM2-16GB',
        'compute_capability': '7.0',
        'driver': '580',
        'model': 'Qwen3.8-27B-GSQ-RCO-IQ3_S (llama.cpp llama-server)',
        'mutmut': '3.9.0',
        'corpus': 'MBPP reference solutions used as modules, 200 sampled tasks',
    },
    'summary': summary,
    'entries': entries,
}
out_p.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out_p, 'entries', len(entries))
