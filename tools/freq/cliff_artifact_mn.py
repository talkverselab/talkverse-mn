#!/usr/bin/env python3
"""절벽구간 분석 아티팩트(몽골어) — data/freq/cliff_analysis_mn.json → data/freq/artifact/index.html + words.json.
  python3 tools/freq/cliff_mn.py && python3 tools/freq/cliff_artifact_mn.py"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
A = json.load(open(R / 'data/freq/cliff_analysis_mn.json', encoding='utf-8'))
out = R / 'data/freq/artifact'
(out / 'words.json').write_text(json.dumps([{'level': l['level'], 'list': l['list']} for l in A['levels']], ensure_ascii=False), encoding='utf-8')
E = A['ends']
data = {'levels': [{k: v for k, v in l.items() if k != 'list'} for l in A['levels']], 'ends': E, 'old': A['old'], 'tokens': A['tokens'], 'types': A['types'],
        'talk': A['talk'], 'curves': A['curves'], 'glossed': A['glossed'], **{k: A[k] for k in ('rawTokens', 'dropped', 'wordOnly', 'affTop', 'affShare', 'plan', 'top')}}
html = (R / 'tools/freq/cliff_artifact_mn.html').read_text(encoding='utf-8').replace('/*DATA*/', json.dumps(data, ensure_ascii=False))
(out / 'index.html').write_text(html, encoding='utf-8')
print(len(html), (out / 'words.json').stat().st_size)
