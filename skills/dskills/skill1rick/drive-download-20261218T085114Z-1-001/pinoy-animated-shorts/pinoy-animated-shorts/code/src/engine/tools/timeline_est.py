#!/usr/bin/env python3
"""ENGINE tool: PLACEHOLDER timeline.ts from a script with timed shot markers, before the real voice exists.
usage: python timeline_est.py <script.txt> <out timeline.ts>
  script.txt: [shot@seconds] words ...  and a final [END@seconds]. Words are spread over each shot by length,
  with a small pause after punctuation. Replace with timeline.py (real Whisper timings) once the voice is recorded."""
import json, re, sys
src, out = sys.argv[1:3]
toks = open(src, encoding='utf-8').read().split()
shots, cur = [], None
for t in toks:
    m = re.fullmatch(r'\[(\w+)@([\d.]+)\]', t)
    if m:
        cur = {'name': m.group(1), 't': float(m.group(2)), 'w': []}; shots.append(cur)
    else:
        cur['w'].append(t)
end = shots[-1]['t'] if shots[-1]['name'] == 'END' else shots[-1]['t'] + 4
shots = [s for s in shots if s['name'] != 'END']
W = []
for i, s in enumerate(shots):
    a = s['t'] + 0.12; b = (shots[i + 1]['t'] if i + 1 < len(shots) else end) - 0.3
    wt = [max(2, len(re.sub(r'[^\w]', '', w))) + (5 if re.search(r'[.,?!:…]["\']?$', w) else 0) for w in s['w']]
    tot = sum(wt); t = a
    for w, k in zip(s['w'], wt):
        dur = (b - a) * k / tot; pause = (b - a) * 5 / tot if re.search(r'[.,?!:…]["\']?$', w) else 0
        W.append([w, round(t, 3), round(t + dur - pause, 3)]); t += dur
caps, i = [], 0
while i < len(W):
    j = i
    while j + 1 < len(W) and j - i < 2 and not re.search(r'[,.?!;:…]["\']?$', W[j][0]) and W[j + 1][1] - W[j][2] <= 0.25: j += 1
    caps.append([i, j]); i = j + 1
real = {s['name']: s['t'] for s in shots}
J = json.dumps
open(out, 'w', encoding='utf-8').write(f'''// PLACEHOLDER timeline (estimated from the script by engine/tools/timeline_est.py). Regenerate from the real voice with timeline.py.
export const FPS = 30;
export const OLD_TOTAL = {round(end * 30)};
export const WORDS: [string, number, number][] = {J(W, ensure_ascii=False)};
export const CAPS: [number, number][] = {J(caps)};
export const SHOT_START: Record<string, number> = {J({k: round(v * 30) for k, v in real.items()})};
export const SHOT_REAL: Record<string, number> = {J(real)};
export const WORDS_REAL: [string, number, number][] = WORDS;
export const END_REAL = {end:.2f};
export const VOICE_END = {end:.3f};
export const WARP: [number, number][] = [[0, 0], [{end:.3f}, {end:.3f}]];
export const warp = (t: number) => t;
''')
print('shots', len(shots), 'words', len(W), 'caps', len(caps), 'end', end)
