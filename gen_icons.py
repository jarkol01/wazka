#!/usr/bin/env python3
"""Generator ikon Ważki: ważka (kremowa) na tle mchu.
Tworzy: icon-512.png, icon-512-maskable.png, icon-192.png, apple-touch-icon.png (180), favicon-32.png
Wymaga: Pillow.
"""
from PIL import Image, ImageDraw

MOSS = (63, 107, 79, 255)        # #3F6B4F
MOSS_DEEP = (47, 82, 60, 255)    # #2F523C
CREAM = (245, 240, 230, 255)     # #F5F0E6
INK = (33, 48, 39, 255)          # #213027

SS = 4  # supersampling


def wing(size, rx, ry, alpha=235):
    """Pojedyncze skrzydło: wypełniona elipsa na przezroczystym tle."""
    img = Image.new("RGBA", (rx * 2 + 8, ry * 2 + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 4, rx * 2 + 4, ry * 2 + 4], fill=CREAM[:3] + (alpha,))
    return img


def draw_dragonfly(img, cx, cy, scale):
    """Geometryczna ważka: 2 pary skrzydeł (rotowane elipsy), korpus, głowa."""
    s = scale
    # skrzydła: (rx, ry, offset_x, offset_y, kąt)
    wings = [
        (int(150 * s), int(46 * s), int(-118 * s), int(-52 * s), -22),   # górne lewe
        (int(150 * s), int(46 * s), int(118 * s), int(-52 * s), 22),     # górne prawe
        (int(118 * s), int(38 * s), int(-96 * s), int(34 * s), -34),     # dolne lewe
        (int(118 * s), int(38 * s), int(96 * s), int(34 * s), 34),       # dolne prawe
    ]
    for rx, ry, ox, oy, ang in wings:
        w = wing(img.size, rx, ry, alpha=225)
        w = w.rotate(ang, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(w, (cx + ox - w.width // 2, cy + oy - w.height // 2))

    d = ImageDraw.Draw(img)
    # korpus: zwężający się ogon z zaokrąglonych odcinków
    body_w = int(26 * s)
    top = cy - int(95 * s)
    bottom = cy + int(205 * s)
    d.rounded_rectangle([cx - body_w // 2, top, cx + body_w // 2, cy + int(60 * s)],
                        radius=body_w // 2, fill=CREAM)
    tail_w = int(16 * s)
    d.rounded_rectangle([cx - tail_w // 2, cy + int(40 * s), cx + tail_w // 2, bottom],
                        radius=tail_w // 2, fill=CREAM)
    # przewężenia ogona (rytm segmentów)
    for i in range(3):
        yy = cy + int((85 + i * 42) * s)
        d.rectangle([cx - tail_w // 2 - 1, yy, cx + tail_w // 2 + 1, yy + int(7 * s)], fill=MOSS)
    # głowa
    head_r = int(34 * s)
    d.ellipse([cx - head_r, top - int(50 * s), cx + head_r, top - int(50 * s) + head_r * 2], fill=CREAM)


def base(size, full_bleed_margin=0.0):
    """Kwadrat mchu z delikatnym pionowym przejściem tonalnym."""
    big = size * SS
    img = Image.new("RGBA", (big, big), MOSS)
    d = ImageDraw.Draw(img)
    for y in range(big):
        t = y / big
        r = int(MOSS[0] + (MOSS_DEEP[0] - MOSS[0]) * t * 0.7)
        g = int(MOSS[1] + (MOSS_DEEP[1] - MOSS[1]) * t * 0.7)
        b = int(MOSS[2] + (MOSS_DEEP[2] - MOSS[2]) * t * 0.7)
        d.line([(0, y), (big, y)], fill=(r, g, b, 255))
    # ważka — przy maskowalnej ikonie zmniejszona (strefa bezpieczna 80%)
    sc = (1.0 - full_bleed_margin) * (big / 512.0) * 0.62
    draw_dragonfly(img, big // 2, int(big * 0.44), sc)
    return img.resize((size, size), Image.LANCZOS)


def main():
    base(512).save("icon-512.png")
    base(512, full_bleed_margin=0.22).save("icon-512-maskable.png")
    base(192).save("icon-192.png")
    base(180).save("apple-touch-icon.png")
    base(32).save("favicon-32.png")
    print("OK: icon-512, icon-512-maskable, icon-192, apple-touch-icon(180), favicon-32")


if __name__ == "__main__":
    main()
