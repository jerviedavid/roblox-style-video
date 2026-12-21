import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TAKE = ROOT.parents[3] / "video" / "productions" / "vintage-paper-boat-kept-coming-back-v1" / "narration-take2"


def main():
    spec = json.loads((ROOT / "narration-spec.json").read_text(encoding="utf-8"))
    expected = []
    for segment in spec["narration"]["segments"]:
        expected.extend(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?[.,?!:]?", segment["text"]))

    words_path = TAKE / "words-raw.json"
    words = json.loads(words_path.read_text(encoding="utf-8"))
    if len(expected) != len(words):
        raise ValueError(f"Expected {len(expected)} words but transcription produced {len(words)}")
    for item, word in zip(words, expected):
        item["w"] = word
    (TAKE / "words.json").write_text(
        json.dumps(words, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Corrected {len(words)} words while preserving Chatterbox transcription timestamps")


if __name__ == "__main__":
    main()
