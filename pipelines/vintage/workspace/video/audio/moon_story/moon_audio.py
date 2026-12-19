import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsp import SR, lp, pan, place, read_wav, rng, smooth_noise, write_wav
import instruments as I


voice, sample_rate = read_wav(sys.argv[1] if len(sys.argv) > 1 else "voice48.wav")
if sample_rate != SR:
    raise ValueError(f"Expected {SR} Hz voice audio, got {sample_rate} Hz")
sample_count = voice.shape[1]
duration = sample_count / SR
random = rng(73)
midi_to_hz = I.m2f

music = np.zeros((2, sample_count))
chords = [
    ([57, 60, 64], 45),
    ([53, 57, 60], 41),
    ([55, 60, 64], 48),
    ([55, 59, 62], 43),
]
beat = 60 / 76
bar_length = 4 * beat
bar, start = 0, 0.0
while start < duration:
    notes, root = chords[(bar // 2) % len(chords)]
    bar_duration = min(bar_length, duration - start)
    place(
        music,
        I.pad([midi_to_hz(n) for n in notes], bar_duration, 0.16, random, att=0.65, rel=0.8, warm=900),
        start,
    )
    place(music, pan(I.pluck(midi_to_hz(root), 0.16, random, dur=1.6, bright=0.18), -0.12), start)
    tones = notes + [notes[0] + 12]
    for i, index in enumerate([0, 2, 1, 3, 2, 1, 2, 3]):
        note_time = start + i * beat / 2
        if note_time < duration:
            place(
                music,
                pan(I.vibes(midi_to_hz(tones[index] + 12), 0.12, random, dur=1.05), 0.2 * (-1) ** i),
                note_time,
            )
    start += bar_length
    bar += 1

for frame, note in [(0, 76), (505, 79), (842, 84), (1435, 81)]:
    at = frame / 30
    if at < duration:
        place(music, pan(I.musicbox(midi_to_hz(note), 0.12, random, dur=1.8), 0.18), at)

music[:, :min(sample_count, int(0.7 * SR))] *= np.linspace(0, 1, min(sample_count, int(0.7 * SR)))[None, :]
fade_samples = min(sample_count, int(1.5 * SR))
music[:, -fade_samples:] *= np.linspace(1, 0, fade_samples)[None, :]
write_wav("music.wav", music)

sfx = np.zeros((2, sample_count))
time = np.arange(sample_count) / SR
wind = lp(random.standard_normal(sample_count), 700)
wind *= 0.35 + 0.65 * (0.5 + 0.5 * smooth_noise(sample_count, random, 0.09))
water = lp(random.standard_normal(sample_count), 1200)
water *= (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.22 * time))) ** 2
place(sfx, pan(wind, -0.15), 0, 0.12)
place(sfx, pan(water, 0.2), 0, 0.1)

for frame, note, velocity in [(500, 60, 0.18), (545, 84, 0.2), (835, 88, 0.16), (1450, 91, 0.22)]:
    at = frame / 30
    if at < duration:
        place(sfx, pan(I.glock(midi_to_hz(note), velocity, random, dur=1.2), 0.25), at)

write_wav("sfx.wav", sfx)
print(f"Music and ambience stems written for {duration:.2f}s of narration")
