"""contact sheet from a folder of fNNNNN.jpg stills: python sheet_dir.py <dir> <out.jpg> [cols] [thumb width]"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1:3]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8; tw = int(sys.argv[4]) if len(sys.argv) > 4 else 220
fs = sorted(glob.glob(os.path.join(d, 'f*.jpg')))
ims = [Image.open(f) for f in fs]; th = int(tw * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (cols * tw, rows * (th + 18)), 'white'); g = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * tw, (i // cols) * (th + 18); S.paste(im.resize((tw, th)), (x, y + 18))
    fr = int(os.path.basename(f)[1:6]); g.text((x + 4, y + 3), f'{fr / 30:.1f}s', fill='black')
S.save(out, quality=88); print(out, len(fs))
