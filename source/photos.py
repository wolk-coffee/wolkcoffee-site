#!/usr/bin/env python3
"""Turn original photos into web photos: python3 photos.py ORIGINALS_FOLDER

Crops, converts to sRGB, drops camera data (location included) and writes two widths
to source/photos/. Originals stay out of this public repository.
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

OUT = Path(__file__).parent / "photos"
WIDTHS = (640, 1280)
# name: (part of the original file name, crop as fractions left, top, right, bottom)
SHOTS = {
    "menemen": ("IMG_0254", (0, 0, 1, 1)),
    "menemen-bowl": ("IMG_0253", (0, .1, 1, .9)),
    "menemen-feta": ("IMG_0070", (0, 0, 1, .71)),
    "avocado-egg": ("IMG_0451", (0, .06, 1, 1)),
    "avocado-egg-side": ("IMG_0452", (0, .17, 1, .92)),
    "avocado-toast": ("IMG_0033", (0, .235, 1, .885)),
    "feta-pepper": ("IMG_0261", (0, .06, 1, .955)),
    "cheesecake": ("DSC06822", (0, 0, 1, 1)),
    "cheesecake-slice": ("DSC06882", (0, 0, 1, 1)),
    "honey-cake": ("DSC06944", (0, 0, 1, 1)),
    "napoleon": ("2025-11-18_18.42.56", (0, 0, 1, 1)),
    "cinnamon-buns": ("DSC06392", (0, 0, 1, 1)),
}
SHARE = ("menemen", (0, .28, 1, .28 + .525 * 3 / 4))  # 1200x630 link preview


def load(path):
    im = ImageOps.exif_transpose(Image.open(path))
    icc = im.info.get("icc_profile")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                       ImageCms.createProfile("sRGB"), outputMode="RGB")
    return im.convert("RGB")


def crop(im, box):
    w, h = im.size
    return im.crop((round(box[0] * w), round(box[1] * h),
                    round(box[2] * w), round(box[3] * h)))


def save(im, name, quality=72):
    clean = Image.new("RGB", im.size)
    clean.paste(im)
    clean.save(OUT / name, quality=quality, progressive=True, optimize=True)


def main():
    src = Path(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    for name, (part, box) in SHOTS.items():
        found = sorted(src.glob(f"*{part}*"))
        if not found:
            print("no original for", name)
            continue
        im = crop(load(found[0]), box)
        for w in WIDTHS:
            w2 = min(w, im.width)
            save(im.resize((w2, round(im.height * w2 / im.width)), Image.LANCZOS),
                 f"{name}-{w}.jpg")
        if name == SHARE[0]:
            save(crop(load(found[0]), SHARE[1]).resize((1200, 630), Image.LANCZOS),
                 "share.jpg", 84)
        print(name, im.size)


if __name__ == "__main__":
    main()
