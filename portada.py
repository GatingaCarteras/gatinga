#!/usr/bin/env python3
"""Arma la imagen que WhatsApp muestra al compartir el enlace del catálogo (assets/portada-wa.jpg)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
ROOT = Path(__file__).resolve().parent
# (slug, centro vertical del recorte como fracción de la altura)
BOLSOS = [
 ("tote-coach-cafe-con-franja-2500", .34), ("cartera-charles-y-keith-fucsia-acolchada-150", .27),
 ("cartera-kate-spade-bordo-1350", .33), ("tote-marc-jacobs-negro-pequeno-1700", .22),
 ("cartera-longchamp-de-cuero-cafe-1500", .34), ("cartera-bebe-corazon-roja-150", .38),
 ("cartera-tory-burch-cafe-1200", .34), ("cartera-guess-negra-acolchada-con-tachas-650", .40),
]
W, H, G, CENTRO = 1200, 630, 8, 372
tw, th = (W - CENTRO - G * 6) // 4, (H - G * 3) // 2
lienzo = Image.new("RGB", (W, H), "#f7a8c4")
for i, (slug, cy) in enumerate(BOLSOS):
    im = ImageOps.exif_transpose(Image.open(ROOT / "fotos" / slug / "1.jpg")).convert("RGB")
    cw = int(im.width * .80); ch = int(cw * th / tw)
    x0 = (im.width - cw) // 2; y0 = max(0, min(im.height - ch, int(im.height * cy - ch / 2)))
    t = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((tw, th), Image.LANCZOS)
    lado, k = divmod(i, 4)
    x = G + (k % 2) * (tw + G) + lado * (2 * (tw + G) + CENTRO + G)
    lienzo.paste(t, (x, G + (k // 2) * (th + G)))
d = ImageDraw.Draw(lienzo)
R = 150; cx, cy = W // 2, 232
d.ellipse([cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12], fill="#000")
d.ellipse([cx - R - 7, cy - R - 7, cx + R + 7, cy + R + 7], fill="#fff")
logo = Image.open(ROOT / "assets" / "logo.png").convert("RGBA").resize((2 * R, 2 * R), Image.LANCZOS)
lienzo.paste(logo, (cx - R, cy - R), logo)
f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)
f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
d.text((cx, 452), "Carteras", font=f2, fill="#000", anchor="mm")
d.rounded_rectangle([cx - 160, 484, cx + 160, 560], 38, fill="#000")
d.text((cx, 522), "desde 40 Bs", font=f1, fill="#fff", anchor="mm")
d.text((cx, 592), "Santa Cruz, Bolivia", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24), fill="#000", anchor="mm")
lienzo.save(ROOT / "assets" / "portada-wa.jpg", "JPEG", quality=86, optimize=True, progressive=True)
print((ROOT / "assets" / "portada-wa.jpg").stat().st_size // 1024, "KB")
