"""Turn a SolidWorks drawing PDF into protected sheet pictures for the Drawings section.

    python tools/prep_drawings.py <slug> <file.pdf>

The PDF itself is never copied into the site. Each page becomes:
  drawings/<slug>/sheets/NN.webp  - full size, watermarked, cut into blocks and shuffled
                                    (the viewer puts the blocks back together on a canvas,
                                    so a saved file is a jumble)
  drawings/<slug>/thumbs/NN.webp  - small watermarked preview
  drawings/<slug>/cover.webp      - first page, medium size, for the home page card
and drawings/<slug>/sheets.json describes them. Then run  python tools/build.py.
Needs pypdfium2 and Pillow (not used by build.py).
"""
import json
import math
import random
import shutil
import sys
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WIDTH = 3200          # full-size sheet width in pixels (A3 text stays sharp when zoomed)
GX, GY = 12, 8        # shuffle grid
MARK = "Naveen Himasara  ·  view only"


def font(size):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def watermark(im):
    w, h = im.size
    layer = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(max(18, w // 60))
    tw = d.textlength(MARK, font=f)
    step_x, step_y = int(tw + w * 0.08), int(w * 0.09)
    for row, y in enumerate(range(0, h * 2, step_y)):
        for x in range(-step_x + (row % 2) * step_x // 2, w * 2, step_x):
            d.text((x, y), MARK, font=f, fill=(90, 110, 160, 34))
    layer = layer.rotate(28, resample=Image.BICUBIC)
    layer = layer.crop((w // 2, h // 2, w // 2 + w, h // 2 + h))
    out = im.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


def scramble(im, seed):
    w, h = im.size
    bw, bh = math.ceil(w / GX / 16) * 16, math.ceil(h / GY / 16) * 16
    padded = Image.new("RGB", (bw * GX, bh * GY), "white")
    padded.paste(im, (0, 0))
    perm = list(range(GX * GY))
    random.Random(seed).shuffle(perm)
    out = Image.new("RGB", padded.size, "white")
    for j, src in enumerate(perm):          # block j of the file holds original block perm[j]
        sx, sy = (src % GX) * bw, (src // GX) * bh
        dx, dy = (j % GX) * bw, (j // GX) * bh
        out.paste(padded.crop((sx, sy, sx + bw, sy + bh)), (dx, dy))
    return out, {"bw": bw, "bh": bh, "gx": GX, "gy": GY, "perm": perm}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    slug, pdf = sys.argv[1], Path(sys.argv[2])
    base = ROOT / "drawings" / slug
    for sub in ("sheets", "thumbs"):
        shutil.rmtree(base / sub, ignore_errors=True)
        (base / sub).mkdir(parents=True)
    doc = pdfium.PdfDocument(str(pdf))
    sheets = []
    for i in range(len(doc)):
        page = doc[i]
        scale = WIDTH / page.get_width()
        im = watermark(page.render(scale=scale).to_pil().convert("RGB"))
        name = f"{i + 1:02d}.webp"
        sc, meta = scramble(im, f"{slug}-{i}")
        sc.save(base / "sheets" / name, "WEBP", lossless=True, method=6)
        th = im.copy()
        th.thumbnail((360, 360), Image.LANCZOS)
        th.save(base / "thumbs" / name, "WEBP", quality=80)
        if i == 0:
            cv = im.copy()
            cv.thumbnail((1000, 1000), Image.LANCZOS)
            cv.save(base / "cover.webp", "WEBP", quality=82)
        sheets.append(dict(meta, f=name, w=im.width, h=im.height))
        print(f"{slug} sheet {i + 1}/{len(doc)}  {(base / 'sheets' / name).stat().st_size // 1024} KB")
    (base / "sheets.json").write_text(json.dumps(sheets, separators=(",", ":")), encoding="utf-8")
    total = sum(p.stat().st_size for p in base.rglob("*.webp")) // 1024
    print(f"done: {len(sheets)} sheets, {total} KB")


if __name__ == "__main__":
    main()
