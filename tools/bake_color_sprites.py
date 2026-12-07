#!/usr/bin/env python3
"""Generate manager/ui_color_atlas.h:
- Row 0 (y=0, 8x 64x64 = 512x64): BT360's 100% original 3D acrylic crystal
  A/B/X/Y, Guide Orb, LB, RB, and 3D D-Pad sprites.
- Pad bank (y=64, 5x 360x240): normalized controller test overlays from
  AL2009man/Gamepad-Asset-Pack (MIT License, tools/icons/pads/*.png).
- Welcome lockup (y=1264, 360x300): Blue360 stacked crystal lockup
  (assets/aurora/welcome_lockup.png).

PackBits RLE-compressed ARGB8888 (D3DFMT_LIN_A8R8G8B8 big-endian [A,R,G,B]).
"""
import os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_H = os.path.join(ROOT, "manager", "ui_color_atlas.h")
OUT_PNG = os.path.join(ROOT, "build", "color_sprites_preview.png")
WELCOME_LOGO = os.path.join(ROOT, "assets", "aurora", "welcome_lockup.png")
CREATOR_PHOTO = os.path.join(ROOT, "assets", "aurora", "creator_gamerpic.png")  # About gamercard, 80x80
PADS_DIR = os.path.join(ROOT, "tools", "icons", "pads")
FONT_BOLD = os.path.join(ROOT, "tools", "fonts", "selawkb.ttf")

ATLAS_W = 512
S = 64
SS = 8
BIG = S * SS
SPRITE_COUNT = 8

PAD_W = 360
PAD_H = 240
PAD_FILES = [
    "pad_x360.png",      # 0: Xbox 360 (BT_PAD_UNKNOWN / BT_PAD_GENERIC_HID)
    "pad_xbox_ble.png",  # 1: Xbox One S / Series X|S BLE (BT_PAD_XBOX_BLE)
    "pad_ds4.png",       # 2: DualShock 4 / DS3 (BT_PAD_DS4, BT_PAD_DS3)
    "pad_dualsense.png", # 3: DualSense (BT_PAD_DUALSENSE)
    "pad_switch.png",    # 4: Nintendo Switch Pro (BT_PAD_SWITCH_PRO)
]
PAD_COUNT = len(PAD_FILES)
PAD_Y = S
LOGO_Y = PAD_Y + PAD_H * PAD_COUNT


def circle_mask(r_frac, blur=0, cx=0.5, cy=0.5):
    m = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(m).ellipse(
        ((cx - r_frac) * BIG, (cy - r_frac) * BIG, (cx + r_frac) * BIG, (cy + r_frac) * BIG),
        fill=255,
    )
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m


def jewel_gem(col_core, col_mid, col_dark, ch):
    """Xbox 360 acrylic 3D jewel button: dark bezel, translucent dome, bottom caustic glow,
    crisp curved upper glass reflection, and recessed 3D letter."""
    out = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))

    sh = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 150))
    out.paste(sh, (0, int(BIG * 0.03)), circle_mask(0.455, BIG * 0.022))

    yy, xx = np.mgrid[0:BIG, 0:BIG]
    nx = (xx - BIG * 0.5) / (BIG * 0.45)
    ny = (yy - BIG * 0.5) / (BIG * 0.45)

    bezel = np.zeros((BIG, BIG, 4), dtype=np.float32)
    b_shade = np.clip(0.35 - 0.25 * ny, 0.08, 0.55)
    for c in range(3):
        bezel[..., c] = col_dark[c] * 0.35 + 255.0 * b_shade * 0.32
    bezel[..., 3] = np.asarray(circle_mask(0.455), dtype=np.float32)
    out.alpha_composite(Image.fromarray(bezel.clip(0, 255).astype(np.uint8), "RGBA"))

    dome_m = circle_mask(0.415)
    nz = np.sqrt(np.clip(1.0 - (nx * 1.08) ** 2 - (ny * 1.08) ** 2, 0.0, 1.0))
    caustic = np.exp(-((nx * 1.2) ** 2 + ((ny - 0.26) * 1.45) ** 2) * 2.2)
    edge_dark = np.clip((1.0 - nz) ** 1.6, 0.0, 1.0)

    dome = np.zeros((BIG, BIG, 4), dtype=np.float32)
    for c in range(3):
        base = col_mid[c] * (1.0 - 0.55 * edge_dark) + (col_core[c] - col_mid[c]) * caustic * 0.92
        top_lift = np.clip(-ny * 0.55, 0.0, 0.35) * nz
        dome[..., c] = base + (255.0 - base) * top_lift
    dome[..., 3] = np.asarray(dome_m, dtype=np.float32)
    out.alpha_composite(Image.fromarray(dome.clip(0, 255).astype(np.uint8), "RGBA"))

    font = ImageFont.truetype(FONT_BOLD, int(33 * SS))
    lm = Image.new("L", (BIG, BIG), 0)
    dl = ImageDraw.Draw(lm)
    bb = dl.textbbox((0, 0), ch, font=font)
    tx = (BIG - (bb[2] - bb[0])) / 2 - bb[0]
    ty = (BIG - (bb[3] - bb[1])) / 2 - bb[1] - SS * 0.8
    dl.text((tx, ty), ch, font=font, fill=255)
    lsh = lm.filter(ImageFilter.GaussianBlur(1.6 * SS))
    out.paste((int(col_dark[0] * 0.4), int(col_dark[1] * 0.4), int(col_dark[2] * 0.4), 195), (0, int(1.6 * SS)), lsh)
    out.paste((252, 254, 255, 255), (0, 0), lm)

    hl = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(hl).ellipse((BIG * 0.17, BIG * 0.10, BIG * 0.83, BIG * 0.52), fill=185)
    cut = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(cut).ellipse((BIG * 0.14, BIG * 0.25, BIG * 0.86, BIG * 0.66), fill=255)
    hl = ImageChops.subtract(hl, cut.filter(ImageFilter.GaussianBlur(BIG * 0.015)))
    hl = ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(BIG * 0.008)), dome_m)
    out.alpha_composite(Image.merge("RGBA", (Image.new("L", (BIG, BIG), 255),) * 3 + (hl,)))

    return out.resize((S, S), Image.Resampling.LANCZOS)


def guide_orb_3d():
    """Metallic silver Guide sphere with recessed glowing emerald X."""
    out = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    sh = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 150))
    out.paste(sh, (0, int(BIG * 0.03)), circle_mask(0.46, BIG * 0.02))

    out.alpha_composite(Image.composite(
        Image.new("RGBA", (BIG, BIG), (58, 64, 70, 255)),
        Image.new("RGBA", (BIG, BIG)), circle_mask(0.46),
    ))
    out.alpha_composite(Image.composite(
        Image.new("RGBA", (BIG, BIG), (92, 212, 24, 255)),
        Image.new("RGBA", (BIG, BIG)), circle_mask(0.43),
    ))

    yy, xx = np.mgrid[0:BIG, 0:BIG]
    nx = (xx - BIG * 0.44) / (BIG * 0.40)
    ny = (yy - BIG * 0.36) / (BIG * 0.40)
    dist = np.sqrt(nx * nx + ny * ny)
    v = np.clip(252.0 - 118.0 * np.clip(dist, 0.0, 1.1), 115.0, 252.0)
    dome = np.stack([v, v + 2, v + 5, np.asarray(circle_mask(0.385), dtype=np.float32)], axis=-1).clip(0, 255).astype(np.uint8)
    out.alpha_composite(Image.fromarray(dome, "RGBA"))

    xm = Image.new("L", (BIG, BIG), 0)
    dx = ImageDraw.Draw(xm)
    w = int(BIG * 0.072)

    def curve(p0, p1, p2):
        pts = []
        for i in range(41):
            t = i / 40.0
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            pts.append((x * BIG, y * BIG))
        dx.line(pts, fill=255, width=w, joint="curve")
        for px, py in (pts[0], pts[-1]):
            dx.ellipse((px - w / 2, py - w / 2, px + w / 2, py + w / 2), fill=255)

    curve((0.30, 0.28), (0.52, 0.42), (0.68, 0.74))
    curve((0.70, 0.28), (0.48, 0.42), (0.32, 0.74))
    xm = ImageChops.multiply(xm, circle_mask(0.38))

    out.paste((22, 68, 8, 200), (0, int(1.2 * SS)), xm.filter(ImageFilter.GaussianBlur(1.0 * SS)))
    xg = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    dg = ImageDraw.Draw(xg)
    for y in range(BIG):
        t = y / BIG
        dg.line((0, y, BIG, y), fill=(int(95 - 50 * t), int(218 - 85 * t), int(35 - 20 * t), 255))
    out.alpha_composite(Image.composite(xg, Image.new("RGBA", (BIG, BIG)), xm))

    hl = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(hl).ellipse((BIG * 0.20, BIG * 0.14, BIG * 0.80, BIG * 0.46), fill=115)
    hl = ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(BIG * 0.015)), circle_mask(0.38))
    out.alpha_composite(Image.merge("RGBA", (Image.new("L", (BIG, BIG), 255),) * 3 + (hl,)))
    return out.resize((S, S), Image.Resampling.LANCZOS)


def bumper_sprite(label):
    """White/silver sculpted LB/RB shoulder bumper pill (tints cleanly to lime when pressed)."""
    out = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    m = Image.new("L", (BIG, BIG), 0)
    w, h = BIG * 0.88, BIG * 0.44
    x0, y0 = (BIG - w) / 2, (BIG - h) / 2
    ImageDraw.Draw(m).rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=BIG * 0.16, fill=255)
    out.paste(Image.new("RGBA", (BIG, BIG), (0, 0, 0, 140)), (0, int(BIG * 0.03)), m.filter(ImageFilter.GaussianBlur(BIG * 0.025)))
    out.alpha_composite(Image.composite(Image.new("RGBA", (BIG, BIG), (110, 118, 126, 255)), Image.new("RGBA", (BIG, BIG)), m))

    inner = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(inner).rounded_rectangle(
        (x0 + BIG * 0.025, y0 + BIG * 0.025, x0 + w - BIG * 0.025, y0 + h - BIG * 0.025),
        radius=BIG * 0.135, fill=255,
    )
    body = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    for y in range(BIG):
        t = min(1.0, max(0.0, (y - y0) / h))
        v = int(245 - 65 * t)
        bd.line((0, y, BIG, y), fill=(v, v + 2, v + 5, 255))
    out.alpha_composite(Image.composite(body, Image.new("RGBA", (BIG, BIG)), inner))

    hl = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(hl).rounded_rectangle(
        (x0 + BIG * 0.06, y0 + BIG * 0.04, x0 + w - BIG * 0.06, y0 + h * 0.48),
        radius=BIG * 0.08, fill=120,
    )
    out.alpha_composite(Image.merge("RGBA", (Image.new("L", (BIG, BIG), 255),) * 3 + (hl.filter(ImageFilter.GaussianBlur(BIG * 0.01)),)))

    font = ImageFont.truetype(FONT_BOLD, int(22 * SS))
    dt = ImageDraw.Draw(out)
    bb = dt.textbbox((0, 0), label, font=font)
    tx = (BIG - (bb[2] - bb[0])) / 2 - bb[0]
    ty = (BIG - (bb[3] - bb[1])) / 2 - bb[1] - SS * 0.5
    dt.text((tx, ty + SS), label, font=font, fill=(255, 255, 255, 180))
    dt.text((tx, ty), label, font=font, fill=(32, 36, 42, 255))
    return out.resize((S, S), Image.Resampling.LANCZOS)


def dpad_sprite():
    """3D disc + sculpted metallic cross D-Pad icon."""
    out = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    c = BIG / 2.0
    disc_m = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(disc_m).ellipse((c - BIG * 0.44, c - BIG * 0.44, c + BIG * 0.44, c + BIG * 0.44), fill=255)
    disc = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    dd = ImageDraw.Draw(disc)
    for y in range(BIG):
        t = y / BIG
        v = int(95 - 35 * t)
        dd.line((0, y, BIG, y), fill=(v, v + 2, v + 5, 255))
    out.alpha_composite(Image.composite(disc, Image.new("RGBA", (BIG, BIG)), disc_m))

    arm, span = BIG * 0.14, BIG * 0.36
    cross_m = Image.new("L", (BIG, BIG), 0)
    dc = ImageDraw.Draw(cross_m)
    dc.rounded_rectangle((c - arm, c - span, c + arm, c + span), radius=BIG * 0.04, fill=255)
    dc.rounded_rectangle((c - span, c - arm, c + span, c + arm), radius=BIG * 0.04, fill=255)
    out.paste(Image.new("RGBA", (BIG, BIG), (12, 14, 18, 170)), (0, int(BIG * 0.025)), cross_m.filter(ImageFilter.GaussianBlur(BIG * 0.015)))

    cross = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cross)
    for y in range(BIG):
        t = y / BIG
        v = int(172 - 50 * t)
        cd.line((0, y, BIG, y), fill=(v, v + 2, v + 4, 255))
    out.alpha_composite(Image.composite(cross, Image.new("RGBA", (BIG, BIG)), cross_m))
    return out.resize((S, S), Image.Resampling.LANCZOS)


def fit_pad(path):
    """Tightly crop transparent margin and fit onto normalized 360x240 canvas."""
    im = Image.open(path).convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    sc = min((PAD_W - 8) / im.width, (PAD_H - 8) / im.height)
    im = im.resize((int(round(im.width * sc)), int(round(im.height * sc))), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (PAD_W, PAD_H), (0, 0, 0, 0))
    canvas.alpha_composite(im, ((PAD_W - im.width) // 2, (PAD_H - im.height) // 2))
    return canvas


def packbits_encode(data: bytes) -> bytes:
    """Standard PackBits RLE (0..127 -> n+1 literals, 129..255 -> 257-n repeat)."""
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        # Check for run >= 3 bytes (or >= 2 at end / before another run)
        run_len = 1
        while i + run_len < n and run_len < 128 and data[i + run_len] == data[i]:
            run_len += 1
        if run_len >= 3:
            out.append(257 - run_len)
            out.append(data[i])
            i += run_len
        else:
            lit_start = i
            lit_len = 0
            while i < n and lit_len < 128:
                # Stop literal block if a run of >= 3 starts here
                r = 1
                while i + r < n and r < 3 and data[i + r] == data[i]:
                    r += 1
                if r >= 3 and lit_len > 0:
                    break
                if r >= 3 and lit_len == 0:
                    break
                i += 1
                lit_len += 1
            out.append(lit_len - 1)
            out.extend(data[lit_start : lit_start + lit_len])
    return bytes(out)


def main():
    logo = Image.open(WELCOME_LOGO).convert("RGBA")
    logo_w, logo_h = logo.size
    atlas_h = LOGO_Y + logo_h

    sheet = Image.new("RGBA", (ATLAS_W, atlas_h), (0, 0, 0, 0))

    # Row 0: 8x 64x64 color sprites
    sprites = [
        jewel_gem((145, 255, 65), (36, 152, 14), (14, 66, 6), "A"),
        jewel_gem((255, 95, 78), (205, 28, 22), (88, 10, 8), "B"),
        jewel_gem((95, 185, 255), (22, 92, 215), (8, 36, 102), "X"),
        jewel_gem((255, 228, 72), (226, 152, 12), (112, 68, 4), "Y"),
        guide_orb_3d(),
        bumper_sprite("LB"),
        bumper_sprite("RB"),
        dpad_sprite(),
    ]
    for idx, sp in enumerate(sprites):
        sheet.alpha_composite(sp, (idx * S, 0))

    # Pads bank (y = PAD_Y + i * PAD_H)
    for idx, fname in enumerate(PAD_FILES):
        pad_im = fit_pad(os.path.join(PADS_DIR, fname))
        sheet.alpha_composite(pad_im, (0, PAD_Y + idx * PAD_H))

    # Blue360 stacked crystal welcome lockup
    sheet.alpha_composite(logo, (0, LOGO_Y))

    # Creator gamerpic in the free space right of the lockup
    photo = Image.open(CREATOR_PHOTO).convert("RGBA")
    photo_x, photo_s = logo_w + 8, photo.width
    assert photo.size == (photo_s, photo_s) and photo_x + photo_s <= ATLAS_W and photo_s <= logo_h
    sheet.alpha_composite(photo, (photo_x, LOGO_Y))

    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    sheet.save(OUT_PNG)

    # Convert RGBA -> Xbox 360 D3DFMT_LIN_A8R8G8B8 big-endian byte order [A, R, G, B]
    arr = np.asarray(sheet, dtype=np.uint8)
    argb = np.empty_like(arr)
    argb[..., 0] = arr[..., 3]
    argb[..., 1] = arr[..., 0]
    argb[..., 2] = arr[..., 1]
    argb[..., 3] = arr[..., 2]
    raw = argb.tobytes()
    rle = packbits_encode(raw)

    with open(OUT_H, "w", encoding="ascii", newline="\n") as f:
        f.write("#ifndef BT360_UI_COLOR_ATLAS_H\n")
        f.write("#define BT360_UI_COLOR_ATLAS_H\n")
        f.write("#include <stdint.h>\n")
        f.write("/* Generated by tools/bake_color_sprites.py: 3D crystal buttons, 5 pad overlays, Blue360 lockup */\n")
        f.write(f"#define UI_COLOR_ATLAS_W    {ATLAS_W}u\n")
        f.write(f"#define UI_COLOR_ATLAS_H    {atlas_h}u\n")
        f.write(f"#define UI_COLOR_SPRITE_S   {S}u\n")
        f.write(f"#define UI_COLOR_SPRITE_N   {SPRITE_COUNT}u\n")
        f.write("#define UI_SPRITE_A         0u\n")
        f.write("#define UI_SPRITE_B         1u\n")
        f.write("#define UI_SPRITE_X         2u\n")
        f.write("#define UI_SPRITE_Y         3u\n")
        f.write("#define UI_SPRITE_ORB       4u\n")
        f.write("#define UI_SPRITE_LB        5u\n")
        f.write("#define UI_SPRITE_RB        6u\n")
        f.write("#define UI_SPRITE_DPAD      7u\n")
        f.write(f"/* Controller overlays (MIT, AL2009man/Gamepad-Asset-Pack): {PAD_COUNT}x {PAD_W}x{PAD_H} at y={PAD_Y} */\n")
        f.write(f"#define UI_COLOR_PAD_Y      {PAD_Y}u\n")
        f.write(f"#define UI_COLOR_PAD_W      {PAD_W}u\n")
        f.write(f"#define UI_COLOR_PAD_H      {PAD_H}u\n")
        f.write(f"#define UI_COLOR_PAD_COUNT  {PAD_COUNT}u\n")
        f.write(f"/* Blue360 stacked lockup (assets/aurora/welcome_lockup.png) at (0, {LOGO_Y}) */\n")
        f.write(f"#define UI_COLOR_LOGO_Y     {LOGO_Y}u\n")
        f.write(f"#define UI_COLOR_LOGO_W     {logo_w}u\n")
        f.write(f"#define UI_COLOR_LOGO_H     {logo_h}u\n")
        f.write(f"/* Creator gamerpic (assets/aurora/creator_gamerpic.png) at ({photo_x}, {LOGO_Y}) */\n")
        f.write(f"#define UI_COLOR_PHOTO_X    {photo_x}u\n")
        f.write(f"#define UI_COLOR_PHOTO_Y    {LOGO_Y}u\n")
        f.write(f"#define UI_COLOR_PHOTO_S    {photo_s}u\n")
        f.write(f"#define UI_COLOR_RLE_SIZE   {len(rle)}u\n\n")
        f.write(f"static const uint8_t g_uiColorAtlasRle[{len(rle)}] = {{\n")
        for off in range(0, len(rle), 16):
            chunk = ", ".join(f"0x{b:02X}u" for b in rle[off : off + 16])
            comma = "," if off + 16 < len(rle) else ""
            f.write(f"    {chunk}{comma}\n")
        f.write("};\n")
        f.write("#endif\n")

    print(f"Baked {ATLAS_W}x{atlas_h} atlas: raw={len(raw)} B -> RLE={len(rle)} B -> {OUT_H}")


if __name__ == "__main__":
    main()
