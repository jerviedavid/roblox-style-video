#!/usr/bin/env python3
"""STORY EXAMPLE: the SFX track of "Basket ng Labahan" (02_fe_del_mundo). Real CC0 / CC BY recordings (Openverse, in
public/02_fe_del_mundo/sfx_sources/, credits in CREDITS.md there) placed on story moments taken from the REAL word timings
(words.json + timeline.ts), ducked up to 5 dB under the narrator (if voice.wav exists).
Writes public/02_fe_del_mundo/sfx.wav (48 kHz stereo, voice length) and sfx_cues.json beside this file.
usage (from the code folder):  python src/videos/02_fe_del_mundo/sfx_cues.py [--gaps]
--gaps lists the pauses in the narration (good spots for a sound under a voice).
For your own story: copy this file, change ID, the sound files and the "story accents" block (T(shot, word) = time of a word)."""
import json, re, subprocess, sys, random
import numpy as np
SR = 48000
import os
ID = '02_fe_del_mundo'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')).replace(os.sep, '/')
A = ROOT + f'/public/{ID}/sfx_sources/'
W = json.load(open(ROOT + f'/public/{ID}/words.json', encoding='utf-8'))
ts = open(ROOT + f'/src/videos/{ID}/timeline.ts', encoding='utf-8').read()
SHOT = json.loads(re.search(r'SHOT_REAL[^=]*= (\{.*?\});', ts).group(1))
END = float(re.search(r'END_REAL = ([0-9.]+)', ts).group(1))
order = sorted(SHOT, key=SHOT.get)
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())

def T(shot, word, n=1, edge='s'):
    a = SHOT[shot]; i = order.index(shot); b = SHOT[order[i + 1]] if i + 1 < len(order) else END
    hits = [w for w in W if a - 0.05 <= w['s'] < b and norm(w['w']) == norm(word)]
    if len(hits) < n: raise SystemExit(f'no word {word!r} #{n} in {shot}')
    return hits[n - 1][edge]

if '--gaps' in sys.argv:
    for p, q in zip(W, W[1:]):
        if q['s'] - p['e'] > 0.35: print(f"{p['e']:6.2f}-{q['s']:6.2f}  gap {q['s'] - p['e']:.2f}  after {p['w']!r}")
    sys.exit()

_cache = {}
def load(name):
    if name not in _cache:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', A + name, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        _cache[name] = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    return _cache[name]
db = lambda x: 10 ** (x / 20)
out = np.zeros((int(END * SR) + SR, 2), np.float32)
log = []

def place(name, t, peak=None, rms=None, sl=None, fade_in=0.005, fade_out=0.05, length=None, pan=0.0, rate=1.0, anchor='start', tag=''):
    """put a slice of a recording at t (seconds). peak/rms: target dBFS of the slice. anchor 'peak' puts its loudest 20 ms on t."""
    x = load(name)
    if sl: x = x[int(sl[0] * SR): int((sl[0] + sl[1]) * SR)]
    if rate != 1.0:   # simple resample = pitch+speed (varies repeated takes)
        idx = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
    if length:   # loop with crossfade up to length
        L = int(length * SR); xf = min(int(0.4 * SR), len(x) // 3); y = x.copy()
        while len(y) < L:
            r = np.linspace(0, 1, xf)[:, None]; y[-xf:] = y[-xf:] * (1 - r) + x[:xf] * r; y = np.concatenate([y, x[xf:]])
        x = y[:L]
    x = x.copy(); n = len(x)
    trim = TRIM.get(tag, 0)
    if peak is not None: peak += (ACC if tag != 'crickets' else 6) + trim
    if rms is not None: rms += AMB + trim
    if peak is not None: x *= db(peak) / max(1e-6, np.abs(x).max())
    if rms is not None: x *= db(rms) / max(1e-6, np.sqrt((x ** 2).mean()))
    fi, fo = max(1, int(fade_in * SR)), max(1, int(fade_out * SR))
    x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    if pan: x[:, 0] *= min(1, 1 - pan); x[:, 1] *= min(1, 1 + pan)
    off = 0.0
    if anchor == 'peak':
        e = np.convolve(np.abs(x).max(1), np.ones(960) / 960, 'same'); off = e.argmax() / SR
    s = int((t - off) * SR)
    if s < 0: x = x[-s:]; s = 0
    e = min(len(out), s + len(x)); out[s:e] += x[: e - s]
    log.append({'t': round(t, 2), 'sound': name, 'tag': tag, 'len': round(n / SR, 2), 'peak_db': peak, 'rms_db': rms})

ACC, AMB = 11, 6   # v4 round 2: round 1 sat 16-50 dB under the voice
# round 3: per-cue trims from the measured level against the voice (target: accents 7-14 dB under, beds 20-28 under)
TRIM = {'baskets appear': 6, 'small basket nested': 6, 'calendar flips': 5, 'calendar flips 2': 5, 'thermos': 3, 'bottle gives heat': 5,
        'laundry splash': 4, 'cut to barrio': 3, 'newspaper shown': -3, 'National Scientist hit': -5, 'National Scientist shine': -5,
        'cold wind': 3, 'crickets': 3}
random.seed(7)
# ---- ambience ----
# night crickets (hut + barrio night) from the single chirp, irregular, thinning out toward dawn
dawn_end = T('time', 'linggo', edge='e') + 0.3
t = 0.25
while t < dawn_end:
    out_door = SHOT['barrio'] <= t < SHOT['saksakan']
    fade = min(1.0, max(0.0, (dawn_end - t) / 3.0))
    pk = (-24 if out_door else -30) + random.uniform(-3, 2) + 20 * np.log10(max(fade, 0.05))
    place('crickets.mp3', t, peak=pk, pan=random.uniform(-0.6, 0.6), rate=random.uniform(0.94, 1.06), tag='crickets')
    t += random.uniform(0.55, 1.1) if out_door else random.uniform(0.9, 1.7)
place('cold-wind.mp3', SHOT['cold'] - 0.2, rms=-40, length=SHOT['time'] - SHOT['cold'] + 0.6, fade_in=0.8, fade_out=0.9, tag='cold wind')
place('river-stream.mp3', SHOT['laughed'], rms=-48, length=SHOT['laundry'] - SHOT['laughed'] + 0.3, fade_in=0.6, fade_out=0.4, tag='river far')
place('river-stream.mp3', SHOT['laundry'], rms=-38, sl=(2.0, 8.0), length=END - SHOT['laundry'], fade_in=0.4, fade_out=1.0, tag='river near')

# ---- story accents ----
place('wicker-basket-creak.mp3', T('hook', 'sa') + 0.45, peak=-19, fade_out=0.15, tag='baby into basket')
place('whoosh.mp3', SHOT['barrio'], peak=-24, anchor='peak', fade_out=0.3, tag='cut to barrio')
place('electric-plug-in.mp3', T('saksakan', 'saksakan'), peak=-24, sl=(0.0, 0.7), fade_out=0.25, tag='saksakan buzz')
place('wicker-basket-creak.mp3', T('build', 'dalawang') + 0.15, peak=-17, fade_out=0.15, tag='baskets appear')
place('wicker-basket-creak.mp3', T('build', 'malaki'), peak=-19, rate=1.12, fade_out=0.15, tag='small basket nested')
kh = T('build', 'hot')
for i in range(4):
    place('pop.mp3', kh + (-4 + 7 * i) / 30 + 0.1, peak=-21 + i * 0.5, rate=[1.0, 0.92, 1.08, 0.97][i], tag=f'bottle {i + 1}')
place('water-bottle-slosh.mp3', kh, rms=-36, sl=(1.0, 1.4), fade_in=0.1, fade_out=0.4, tag='bottles slosh')
place('crowd-laughing.mp3', T('doubt', 'labada') - 0.2, rms=-38, sl=(0.0, 2.6), fade_in=0.2, fade_out=0.6, tag='doubters laugh')
place('page-turn.mp3', T('time', 'buong'), peak=-18, anchor='peak', tag='calendar flips')
place('page-turn.mp3', T('time', 'buong') + 0.35, peak=-21, rate=1.15, anchor='peak', tag='calendar flips 2')
place('rooster-crowing.mp3', T('warm', 'basket', edge='e') + 0.25, peak=-24, fade_out=0.6, pan=-0.3, anchor='peak', tag='dawn rooster')
place('sparkle.mp3', T('warm', 'mainit'), peak=-26, sl=(0.0, 1.6), fade_in=0.05, fade_out=0.6, tag='basket stays warm')
place('baby-cooing.mp3', T('warm', 'lumaban', edge='e') + 0.2, peak=-21, fade_out=0.4, anchor='peak', tag='baby lives')
place('pop.mp3', T('thermos', 'thermos'), peak=-21, rate=0.9, tag='thermos')
place('pop.mp3', T('thermos', 'hangin') - 4 / 30 + 0.12, peak=-20, rate=1.1, tag='diagram')
place('water-bottle-slosh.mp3', T('thermos', 'bote'), rms=-37, sl=(3.0, 1.1), fade_in=0.1, fade_out=0.4, tag='bottle gives heat')
place('cloth-rustle.mp3', T('thermos', 'makina') - 4 / 30, peak=-22, sl=(0.0, 1.0), fade_out=0.3, tag='cloth over machine')
place('crowd-laughing.mp3', SHOT['laughed'] + 0.1, peak=-17, fade_in=0.05, fade_out=0.5, tag='they laughed')
place('page-turn.mp3', SHOT['news'] + 1.0, peak=-17, anchor='peak', tag='newspaper shown')
place('impact-bass-1.mp3', T('news', 'national'), peak=-15, tag='National Scientist hit')
place('sparkle.mp3', T('news', 'national') + 0.05, peak=-24, sl=(0.0, 1.8), fade_out=0.7, tag='National Scientist shine')
place('clothes-washing.mp3', T('laundry', 'ginagamit'), peak=-22, tag='laundry splash')
place('clothes-washing.mp3', T('laundry', 'labahan'), peak=-17, rate=0.9, tag='last splash (button)')

# ---- duck under the narrator (up to 5 dB, 30 ms attack / 350 ms release) ----
VOICE = ROOT + f'/public/{ID}/voice.wav'
if not os.path.exists(VOICE): print('no voice.wav yet: SFX not ducked (make the voice first for the real mix)')
else:
  raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VOICE, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
  v = np.frombuffer(raw, np.float32); hop = 480
  rms = np.array([np.sqrt((v[i:i + hop] ** 2).mean() + 1e-12) for i in range(0, len(v), hop)])
  active = (20 * np.log10(rms) > -40).astype(float); g = np.ones_like(active); cur = 1.0
  for i, a in enumerate(active):
      tgt = db(-5) if a else 1.0; k = 0.28 if tgt < cur else 0.028; cur += (tgt - cur) * k; g[i] = cur
  gain = np.interp(np.arange(len(out)), np.arange(len(g)) * hop, g, right=1.0).astype(np.float32)
  out *= gain[:, None]
out = out[: int(round(END * SR))]
pk = np.abs(out).max()
if pk > db(-3): out *= db(-3) / pk
pcm = (np.clip(out, -1, 1) * 32767).astype('<i2').tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-i', '-', ROOT + f'/public/{ID}/sfx.wav'], input=pcm, check=True)
json.dump(log, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfx_cues.json'), 'w'), indent=1)
print('cues', len(log), '(crickets', sum(1 for c in log if c['tag'] == 'crickets'), ') peak', round(20 * np.log10(np.abs(out).max()), 1), 'dBFS  len', round(len(out) / SR, 2))
