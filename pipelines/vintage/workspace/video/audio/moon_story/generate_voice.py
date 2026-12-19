import argparse
import os
import time
from pathlib import Path

import torch
import torchaudio
from chatterbox.tts import ChatterboxTTS


CHUNKS = [
    "Jun was sure the moon was following her. From the park bench, it peeked over her shoulder.",
    "She hurried down the pier. The moon came too. Her brother Kito had a test.",
    "He pointed at the nearby trees: as they walked, the trees slid past the moon. But the moon barely moved.",
    "Then a cloud covered it, and its silver path vanished from the lake. When the cloud drifted away, the path returned, stretching toward their feet.",
    "The moon isn't in the water, Kito said.",
    "It is so far away that our steps barely change where it appears in the sky. That shining path is its light reflected on the rippling lake.",
    "Jun looked up. She waved to the moon. It couldn't wave back, of course. But the water winked, and Jun decided that counted.",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not args.reference.is_file():
        parser.error(f"voice reference does not exist: {args.reference}")

    torch.set_num_threads(min(8, os.cpu_count() or 1))
    print("Loading Chatterbox on CPU...", flush=True)
    model = ChatterboxTTS.from_pretrained(device="cpu")
    audio = []
    started = time.monotonic()
    for index, text in enumerate(CHUNKS, 1):
        print(f"Generating narration chunk {index}/{len(CHUNKS)}...", flush=True)
        with torch.inference_mode():
            generated = model.generate(text, audio_prompt_path=str(args.reference))
        generated = generated.detach().cpu()
        while generated.ndim > 2:
            generated = generated.squeeze(0)
        if generated.ndim == 1:
            generated = generated.unsqueeze(0)
        if generated.shape[0] > 1:
            generated = generated.mean(dim=0, keepdim=True)
        audio.append(generated)
        if index < len(CHUNKS):
            audio.append(torch.zeros((1, int(model.sr * 0.16))))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    torchaudio.save(str(args.output), torch.cat(audio, dim=1), model.sr)
    print(f"Saved {args.output} at {model.sr} Hz in {time.monotonic() - started:.1f}s")


if __name__ == "__main__":
    main()
