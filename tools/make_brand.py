#!/usr/bin/env python3
"""Blue360 official Brand Identity generator.

Uses assets/aurora/icon_blades.png (64 px Blades-style glyph) + SIL OFL fonts
(TitilliumWeb-Bold.ttf, Outfit-Medium.ttf) on the app's Xbox Focus Green palette
(#189900 -> #007600) with Blades curved glass reflection and 3D crystal type.

Outputs:
  assets/aurora/icon.png            128x128 Aurora small icon (Xbox green blade + curved gloss)
  assets/aurora/banner.png          512x128 Aurora banner (icon + 3D 'Blue360' + subtitle)
  assets/aurora/welcome_lockup.png  360x300 Transparent stacked lockup for Manager Welcome screen
  assets/aurora/asset/GL42543336.asset (DXT5 linear 8-in-16 slots 0 & 1 updated)
  assets/brand/*.png                Standalone brand pieces (tile, icon, wordmark, horizontal, stacked, banner)
"""
import io
import math
import os
import struct
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ART = os.path.join(ROOT, "assets", "aurora")
BRAND = os.path.join(ROOT, "assets", "brand")
FONTS = os.path.join(ROOT, "tools", "fonts")
GL_ASSET = os.path.join(ART, "asset", "GL42543336.asset")

# Official Blue360 Brand & Manager UI Palette (#189900 -> #007600)
GREEN_TOP = (24, 153, 0)     # #189900 (T->focusTop)
GREEN_BOT = (0, 118, 0)      # #007600 (T->focusBot)
SHADOW_COL = (6, 26, 4)      # #061A04


def make_blade_bg(w, h):
    """Xbox green vertical gradient with curved upper Blades glass sheen."""
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = y / max(1, h - 1)
        col = tuple(int(GREEN_TOP[i] + (GREEN_BOT[i] - GREEN_TOP[i]) * k) for i in range(3)) + (255,)
        d.line((0, y, w, y), fill=col)
    glass = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    gm = Image.new("L", (w, h), 0)
    ImageDraw.Draw(gm).ellipse((-w * 0.15, -h * 0.9, w * 1.15, h * 0.62), fill=30)
    glass.putalpha(gm)
    img.alpha_composite(glass)
    return img


def make_icon(size=128):
    z = 4
    s = size * z
    tile = make_blade_bg(s, s)
    glyph = Image.open(os.path.join(ART, "icon_blades.png")).convert("RGBA")
    n = int(s * 0.92)
    tile.alpha_composite(glyph.resize((n, n), Image.Resampling.LANCZOS), ((s - n) // 2, (s - n) // 2))
    return tile.resize((size, size), Image.Resampling.LANCZOS)


def draw_tracked(canvas_size, pos, text, font, spacing=0):
    m = Image.new("L", canvas_size, 0)
    d = ImageDraw.Draw(m)
    x, y = pos
    for ch in text:
        d.text((x, y), ch, font=font, fill=255, anchor="ls")
        x += d.textlength(ch, font=font) + spacing
    return m, x - pos[0] - (spacing if text else 0)


def glyph_3d_pass(mask, top_col, bot_col, z, gloss_amp=0.60, extrude_dx=-1.5, extrude_dy=2.2):
    """Blades-matched 3D bevel, bottom-left extrusion shadow, upper rim, and curved diagonal crystal sheen."""
    w, h = mask.size
    bb = mask.getbbox()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if not bb:
        return out
    x0, y0, x1, y1 = bb
    bw, bh = max(1, x1 - x0), max(1, y1 - y0)

    amb = mask.filter(ImageFilter.GaussianBlur(2.0 * z)).point(lambda v: int(v * 0.40))
    out.paste(SHADOW_COL + (255,), (int(extrude_dx * z * 0.6), int(extrude_dy * z * 1.1)), amb)

    ext_m = ImageChops.subtract(
        ImageChops.offset(mask, int(round(extrude_dx * z)), int(round(extrude_dy * z))),
        mask,
    )
    out.paste(SHADOW_COL + (255,), (0, 0), ext_m.point(lambda v: int(v * 0.78)))

    outline = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(3)), mask)
    out.paste(SHADOW_COL + (255,), (0, 0), outline.point(lambda v: int(v * 0.35)))

    arr_m = np.asarray(mask, dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    ty = np.clip((yy - y0) / bh, 0.0, 1.0)
    tx = np.clip((xx - x0) / bw, 0.0, 1.0)

    sweep = 0.56 - 0.14 * np.sin((tx * 0.85 + 0.05) * math.pi * 0.6)
    in_gloss = np.clip((sweep - ty) * 28.0 + 0.5, 0.0, 1.0)

    body = np.zeros((h, w, 4), dtype=np.float32)
    for c in range(3):
        base = top_col[c] + (bot_col[c] - top_col[c]) * (ty * 0.85)
        lit = base + (255.0 - base) * (gloss_amp * in_gloss * (1.0 - 0.35 * ty))
        body[..., c] = np.clip(lit, 0, 255)

    shifted_up = ImageChops.offset(mask, int(1.0 * z), int(1.2 * z))
    top_lip = np.asarray(ImageChops.subtract(mask, shifted_up), dtype=np.float32) / 255.0
    shifted_dn = ImageChops.offset(mask, int(-0.8 * z), int(-1.0 * z))
    bot_lip = np.asarray(ImageChops.subtract(mask, shifted_dn), dtype=np.float32) / 255.0
    for c in range(3):
        body[..., c] = np.clip(body[..., c] + top_lip * 45.0 - bot_lip * 32.0, 0, 255)

    body[..., 3] = np.clip(arr_m * 255.0, 0, 255)
    out.alpha_composite(Image.fromarray(body.astype(np.uint8), "RGBA"))
    return out


def render_wordmark_3d(pt, z=4):
    """Render tight transparent 3D Blades crystal 'Blue360' wordmark."""
    f_b = ImageFont.truetype(os.path.join(FONTS, "TitilliumWeb-Bold.ttf"), pt * z)
    f_3 = ImageFont.truetype(os.path.join(FONTS, "Outfit-Medium.ttf"), int(round(pt * 0.96)) * z)
    cw, ch = int(pt * 8.5 * z), int(pt * 1.45 * z)
    base_y = int(pt * 1.05 * z)
    x0 = 12 * z
    m_b, w_b = draw_tracked((cw, ch), (x0, base_y), "Blue", f_b, 0.55 * z)
    m_3, _ = draw_tracked((cw, ch), (x0 + w_b + 3.5 * z, base_y), "360", f_3, 0.4 * z)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(glyph_3d_pass(m_b, (244, 248, 244), (212, 224, 212), z, gloss_amp=0.62))
    out.alpha_composite(glyph_3d_pass(m_3, (224, 234, 224), (182, 198, 184), z, gloss_amp=0.52))
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def render_subtitle(pt, z=4):
    f_s = ImageFont.truetype(os.path.join(FONTS, "Outfit-Medium.ttf"), int(round(pt * z)))
    cw, ch = int(pt * 24 * z), int(pt * 2.2 * z)
    ms, _ = draw_tracked((cw, ch), (8 * z, int(pt * 1.35 * z)), "Bluetooth controllers & headphones", f_s, 0.3 * z)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sub_sh = ImageChops.offset(ms, int(-0.7 * z), int(1.1 * z))
    out.paste(SHADOW_COL + (165,), (0, 0), sub_sh)
    out.paste((244, 250, 244, 255), (0, 0), ms)
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def make_horizontal_lockup(icon_sz=112, pt=54, with_sub=True, z=4):
    ic = Image.open(os.path.join(ART, "icon_blades.png")).convert("RGBA").resize(
        (icon_sz * z, icon_sz * z), Image.Resampling.LANCZOS
    )
    wm = render_wordmark_3d(pt, z=z)
    sb = render_subtitle(14.5 * (pt / 54.0), z=z) if with_sub else None
    gap = int(16 * (pt / 54.0) * z)
    sub_gap = int(10 * (pt / 54.0) * z)
    rw = max(wm.width, (sb.width + 2 * z) if sb else 0)
    rh = wm.height + ((sub_gap + sb.height) if sb else 0)
    cw, ch = ic.width + gap + rw, max(ic.height, rh)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(ic, (0, (ch - ic.height) // 2))
    ry = (ch - rh) // 2
    out.alpha_composite(wm, (ic.width + gap, ry))
    if sb:
        out.alpha_composite(sb, (ic.width + gap + 2 * z, ry + wm.height + sub_gap))
    return out.resize((cw // z, ch // z), Image.Resampling.LANCZOS)


def make_stacked_lockup(icon_sz=154, pt=64, with_sub=True, z=3):
    ic = Image.open(os.path.join(ART, "icon_blades.png")).convert("RGBA").resize(
        (icon_sz * z, icon_sz * z), Image.Resampling.LANCZOS
    )
    wm = render_wordmark_3d(pt, z=z)
    sb = render_subtitle(17.5 * (pt / 64.0), z=z) if with_sub else None
    g1 = 10 * z
    g2 = 10 * z
    cw = max(ic.width, wm.width, sb.width if sb else 0)
    ch = ic.height + g1 + wm.height + ((g2 + sb.height) if sb else 0)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(ic, ((cw - ic.width) // 2, 0))
    out.alpha_composite(wm, ((cw - wm.width) // 2, ic.height + g1))
    if sb:
        out.alpha_composite(sb, ((cw - sb.width) // 2, ic.height + g1 + wm.height + g2))
    return out.resize((cw // z, ch // z), Image.Resampling.LANCZOS)


def make_banner():
    """512x128 Aurora banner: green Xbox blade + curved gloss + centered 3D crystal horizontal lockup."""
    z = 4
    w, h = 512 * z, 128 * z
    img = make_blade_bg(w, h)

    icon_sz, pt = 104, 52
    ic = Image.open(os.path.join(ART, "icon_blades.png")).convert("RGBA").resize(
        (icon_sz * z, icon_sz * z), Image.Resampling.LANCZOS
    )
    f_blue = ImageFont.truetype(os.path.join(FONTS, "TitilliumWeb-Bold.ttf"), pt * z)
    f_360 = ImageFont.truetype(os.path.join(FONTS, "Outfit-Medium.ttf"), int(round(pt * 0.96)) * z)
    f_sub = ImageFont.truetype(os.path.join(FONTS, "Outfit-Medium.ttf"), int(round(14.5 * (pt / 54.0) * z)))

    cw, ch = int(pt * 8.5 * z), int(pt * 1.45 * z)
    m_b, w_b = draw_tracked((cw, ch), (12 * z, int(pt * 1.05 * z)), "Blue", f_blue, 0.55 * z)
    m_3, _ = draw_tracked((cw, ch), (12 * z + w_b + 3.5 * z, int(pt * 1.05 * z)), "360", f_360, 0.4 * z)
    wm = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    wm.alpha_composite(glyph_3d_pass(m_b, (244, 248, 244), (212, 224, 212), z, gloss_amp=0.62))
    wm.alpha_composite(glyph_3d_pass(m_3, (224, 234, 224), (182, 198, 184), z, gloss_amp=0.52))
    wm = wm.crop(wm.getbbox())

    scw, sch = int(14.5 * 24 * z), int(14.5 * 2.2 * z)
    ms, _ = draw_tracked((scw, sch), (8 * z, int(14.5 * 1.35 * z)), "Bluetooth controllers & headphones", f_sub, 0.3 * z)
    sb = Image.new("RGBA", (scw, sch), (0, 0, 0, 0))
    sub_sh = ImageChops.offset(ms, int(-0.7 * z), int(1.1 * z))
    sb.paste(SHADOW_COL + (165,), (0, 0), sub_sh)
    sb.paste((244, 250, 244, 255), (0, 0), ms)
    sb = sb.crop(sb.getbbox())

    gap = 15 * z
    sub_gap = 9 * z
    rw = max(wm.width, sb.width + 2 * z)
    rh = wm.height + sub_gap + sb.height
    lock_w = ic.width + gap + rw
    x0 = (w - lock_w) // 2
    img.alpha_composite(ic, (x0, (h - ic.height) // 2))
    ry = (h - rh) // 2
    img.alpha_composite(wm, (x0 + ic.width + gap, ry))
    img.alpha_composite(sb, (x0 + ic.width + gap + 2 * z, ry + wm.height + sub_gap))
    return img.resize((512, 128), Image.Resampling.LANCZOS)


def make_welcome_lockup(canvas_w=360, canvas_h=300):
    """Fixed-size transparent PNG (360x300) centered with enlarged stacked lockup for Manager ui_color_atlas.h."""
    lock = make_stacked_lockup(icon_sz=154, pt=64, with_sub=True, z=3)
    assert lock.width <= canvas_w and lock.height <= canvas_h, (lock.size, canvas_w, canvas_h)
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    canvas.alpha_composite(lock, ((canvas_w - lock.width) // 2, (canvas_h - lock.height) // 2))
    return canvas


def to_x360_dxt5(img, w, h):
    """DXT5, linear (untiled), 8-in-16 byte swap, padded to 128-multiples: the layout Aurora's .asset slots use."""
    pw, ph = -(-w // 128) * 128, -(-h // 128) * 128
    canvas = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    canvas.paste(img.convert("RGBA"), (0, 0))
    buf = io.BytesIO()
    canvas.save(buf, "DDS", pixel_format="DXT5")
    raw = buf.getvalue()[128:128 + pw * ph]
    assert len(raw) == pw * ph
    out = bytearray(raw)
    out[0::2], out[1::2] = raw[1::2], raw[0::2]
    return bytes(out)


def put_slot(asset, slot, img):
    """Replace a slot's pixels in an existing RXEA asset (dims, offsets and sizes stay as they are)."""
    e = 0x14 + slot * 0x40
    off, size = struct.unpack(">II", asset[e:e + 8])
    fetch = struct.unpack(">6I", asset[e + 0x28:e + 0x40])
    w, h = (fetch[2] & 0x1FFF) + 1, ((fetch[2] >> 13) & 0x1FFF) + 1
    assert fetch[1] & 0xFF == 0x54 and fetch[0] >> 31 == 0, "expected linear DXT5 8in16"
    assert img.size == (w, h), (img.size, w, h)
    data = to_x360_dxt5(img, w, h)
    assert len(data) == size
    asset[0x800 + off:0x800 + off + size] = data


def main():
    os.makedirs(BRAND, exist_ok=True)
    icon = make_icon(128)
    icon.save(os.path.join(ART, "icon.png"))
    banner = make_banner()
    banner.save(os.path.join(ART, "banner.png"))
    welcome = make_welcome_lockup()
    welcome.save(os.path.join(ART, "welcome_lockup.png"))

    asset = bytearray(open(GL_ASSET, "rb").read())
    assert asset[:4] == b"RXEA"
    put_slot(asset, 0, icon)
    put_slot(asset, 1, banner)
    open(GL_ASSET, "wb").write(asset)

    # Export clean standalone brand kit assets
    make_icon(256).save(os.path.join(BRAND, "blue360_icon_tile.png"))
    Image.open(os.path.join(ART, "icon_blades.png")).convert("RGBA").resize(
        (256, 256), Image.Resampling.LANCZOS
    ).save(os.path.join(BRAND, "blue360_icon_glyph.png"))
    wm = render_wordmark_3d(72, z=3)
    wm.resize((wm.width // 3, wm.height // 3), Image.Resampling.LANCZOS).save(
        os.path.join(BRAND, "blue360_wordmark.png")
    )
    make_horizontal_lockup(128, 62, with_sub=True, z=3).save(
        os.path.join(BRAND, "blue360_lockup_horizontal.png")
    )
    make_stacked_lockup(180, 74, with_sub=True, z=3).save(
        os.path.join(BRAND, "blue360_lockup_stacked.png")
    )
    banner.save(os.path.join(BRAND, "blue360_banner.png"))

    print("Wrote icon.png, banner.png, welcome_lockup.png,", GL_ASSET, "and assets/brand/")


if __name__ == "__main__":
    main()
