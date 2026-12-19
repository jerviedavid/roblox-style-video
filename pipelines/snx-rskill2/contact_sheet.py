"""Create a compact review sheet from rendered Snx frame images."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw


def create_contact_sheet(frames_dir, output):
    frames = sorted(Path(frames_dir).glob("f_*.jpg"))
    if not frames:
        raise FileNotFoundError(f"No rendered frames found in {frames_dir}")
    count = min(12, len(frames))
    picks = [frames[round(i * (len(frames) - 1) / max(count - 1, 1))] for i in range(count)]
    cell_width, cell_height = 270, 500
    columns = 4
    rows = (len(picks) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell_width, rows * cell_height), "white")
    draw = ImageDraw.Draw(sheet)
    for index, frame in enumerate(picks):
        with Image.open(frame) as source:
            image = source.convert("RGB")
            image.thumbnail((cell_width - 12, cell_height - 34))
            x = (index % columns) * cell_width + (cell_width - image.width) // 2
            y = (index // columns) * cell_height + 4
            sheet.paste(image, (x, y))
        draw.text(
            ((index % columns) * cell_width + 8, (index // columns) * cell_height + cell_height - 24),
            frame.stem,
            fill="black",
        )
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination, quality=92)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: contact_sheet.py frames_dir output.jpg")
    create_contact_sheet(sys.argv[1], sys.argv[2])
