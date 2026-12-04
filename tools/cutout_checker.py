#!/usr/bin/env python3
"""Cut a cartoon subject out of an image whose "transparent" checkerboard was painted into the pixels.
The subject has a thick dark outline, so every light region bounded by it is either subject or checkerboard;
checkerboard regions are the ones made of grey squares (many mid-grey pixels, almost no pure white).
Usage: cutout_checker.py in.webp out.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def cutout(img):
    rgb = np.asarray(img.convert("RGB")).astype(np.int16)
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    seeds = (lum > 125) & (lum < 175) & (sat < 12)
    work = Image.fromarray(np.where(lum > 110, 255, 0).astype(np.uint8)).copy()  # copy: fromarray shares a read-only buffer; light regions, split by the outline
    bg = np.zeros(lum.shape, bool)
    ys, xs = np.nonzero(seeds)
    for y, x in zip(ys[::97], xs[::97]):  # sparse seeds are enough: regions are large
        if work.getpixel((int(x), int(y))) != 255:
            continue
        ImageDraw.floodfill(work, (int(x), int(y)), 128)
        a = np.asarray(work)
        reg = a == 128
        v, s = lum[reg], sat[reg]
        is_bg = np.mean((v > 125) & (v < 175) & (s < 12)) > 0.25 and np.mean(v > 238) < 0.15
        if is_bg:
            bg |= reg
        work = Image.fromarray(np.where(reg, 1, a).astype(np.uint8)).copy()  # mark visited
    # swallow the anti-aliased fringe between checkerboard and the dark outline
    grown = np.asarray(Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    bg |= grown & (lum > 70)
    alpha = Image.fromarray(np.where(bg, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    out = img.convert("RGBA")
    out.putalpha(alpha)
    return out


if __name__ == "__main__":
    out = cutout(Image.open(sys.argv[1]))
    assert out.getchannel("A").getpixel((2, 2)) == 0, "corner should be background"
    out.save(sys.argv[2])
    print("saved", sys.argv[2])
