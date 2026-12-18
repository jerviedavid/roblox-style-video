#!/usr/bin/env python3
"""ENGINE tool: word timings for a known script (TTS voice). Whisper finds the times, the SCRIPT gives the spelling.
usage: python align_words.py <script.txt with [shot] markers> <voice.wav> <out words.json> [lang] [model]
Every script token gets a time: matched tokens take Whisper's, the rest are spread between their matched neighbours."""
import json, re, sys, difflib
from faster_whisper import WhisperModel
scr, wav, out = sys.argv[1:4]
lang = sys.argv[4] if len(sys.argv) > 4 else 'tl'
model = sys.argv[5] if len(sys.argv) > 5 else 'medium'
toks = [t for t in open(scr, encoding='utf-8').read().split() if not re.fullmatch(r'\[\w+\]', t)]
norm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower())
m = WhisperModel(model, device='cpu', compute_type='int8')
segs, _ = m.transcribe(wav, language=lang, word_timestamps=True, initial_prompt=' '.join(toks), vad_filter=False)
W = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words if w.word.strip()]
print('whisper words', len(W), 'script tokens', len(toks))
# align on characters so split/merged words still line up: each char of a script token -> whisper word index
A = ''.join(norm(t) for t in toks); B = ''; own = []
for i, (w, _, _) in enumerate(W):
    n = norm(w); B += n; own += [i] * len(n)
sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False); cmap = {}
for blk in sm.get_matching_blocks():
    for k in range(blk.size): cmap[blk.a + k] = blk.b + k
res, pos = [], 0
for t in toks:
    n = len(norm(t)); hits = [cmap[c] for c in range(pos, pos + n) if c in cmap]; pos += n
    if n and len(hits) >= max(1, n // 2):
        i0, i1 = own[hits[0]], own[hits[-1]]; res.append([t, W[i0][1], W[i1][2]])
    else: res.append([t, None, None])
# fill gaps by spreading between neighbours (by character length)
i = 0
while i < len(res):
    if res[i][1] is not None: i += 1; continue
    j = i
    while j < len(res) and res[j][1] is None: j += 1
    t0 = res[i - 1][2] if i > 0 else 0.0
    t1 = res[j][1] if j < len(res) else (W[-1][2] if W else t0 + 0.4 * (j - i))
    L = [max(1, len(norm(res[k][0]))) for k in range(i, j)]; tot = sum(L); c = t0
    for k, l in zip(range(i, j), L):
        d = (t1 - t0) * l / tot; res[k][1], res[k][2] = round(c, 3), round(c + d, 3); c += d
    print('filled', ' '.join(r[0] for r in res[i:j]), f'{t0:.2f}-{t1:.2f}')
    i = j
# monotonic clean-up
for k in range(1, len(res)):
    if res[k][1] < res[k - 1][1]: res[k][1] = res[k - 1][1]
    if res[k][2] < res[k][1]: res[k][2] = res[k][1]
json.dump([{'w': w, 's': round(s, 3), 'e': round(e, 3)} for w, s, e in res], open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('wrote', out, len(res), 'words, matched', sum(1 for r in res if r[1] is not None))
