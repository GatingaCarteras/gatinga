#!/usr/bin/env python3
"""Genera el catálogo de Gatinga Carteras (sitio estático para GitHub Pages).

Entrada:  data/carteras.json  y  fotos/<slug>/*  (originales)
Salida:   index.html, cartera/<slug>/index.html, img/<slug>/*, sitemap.xml

Uso: python3 build.py
"""
import html
import json
import os
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
BASE_URL = os.environ.get("BASE_URL", "https://gatingacarteras.github.io/gatinga").rstrip("/")
DATA = Path(os.environ.get("DATA", ROOT / "data" / "carteras.json"))
FOTOS = Path(os.environ.get("FOTOS", ROOT / "fotos"))
OUT = Path(os.environ.get("OUT", ROOT))
WHATSAPP = "59178422940"
NOMBRE = "Gatinga Carteras"
LEMA = "Carteras y bolsos · Desde 2022 · Santa Cruz, Bolivia"
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VID_EXT = {".mp4", ".mov", ".webm"}

WA_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2C6.5 2 2 6 2 11c0 2 .8 3.9 2.1 5.4L3 22l5.8-1.7'
           'c1 .3 2.1.5 3.2.5 5.5 0 10-4 10-9s-4.5-9-10-9z"/></svg>')


FILTROS = """<div class="filters">
<input id="q" type="search" placeholder="Buscar: Coach, negra, mochila..." aria-label="Buscar carteras">
<div class="chips" id="chips">
<button data-min="0" data-max="999999" class="on">Todas</button>
<button data-min="0" data-max="50">Hasta 50 Bs</button>
<button data-min="51" data-max="200">51 a 200 Bs</button>
<button data-min="201" data-max="1000">201 a 1000 Bs</button>
<button data-min="1001" data-max="999999">Más de 1000 Bs</button>
</div><p class="count" id="count"></p></div>"""

SCRIPT = r"""<script>
(function(){var q=document.getElementById('q'),chips=document.getElementById('chips'),cards=[].slice.call(document.querySelectorAll('#grid .card')),
min=0,max=999999,n=function(s){return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')};
cards.forEach(function(c){c._t=n(c.dataset.t);c._p=+c.dataset.p});
function go(){var t=n(q.value).split(/\s+/).filter(Boolean),k=0;cards.forEach(function(c){var ok=c._p>=min&&c._p<=max&&t.every(function(w){return c._t.indexOf(w)>-1});c.hidden=!ok;if(ok)k++});
document.getElementById('count').textContent=k+(k==1?' cartera':' carteras');document.getElementById('nada').hidden=k>0}
q.addEventListener('input',go);chips.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;
[].forEach.call(chips.children,function(x){x.classList.remove('on')});b.classList.add('on');min=+b.dataset.min;max=+b.dataset.max;go()});go()})();
</script>"""


def e(s):
    return html.escape(str(s), quote=True)


def wa_link(texto):
    return f"https://wa.me/{WHATSAPP}?text={quote(texto)}"


def precio_txt(p):
    if p in (None, ""):
        return "Consultar precio"
    return f"{p:g} Bs" if isinstance(p, (int, float)) else f"{p} Bs"


def guardar_jpg(src, dst, caja, calidad=82, recortar=None):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    if recortar:
        im = ImageOps.fit(im, recortar, Image.LANCZOS, centering=(0.5, 0.45))
    else:
        im.thumbnail(caja, Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "JPEG", quality=calidad, optimize=True, progressive=True)


def portada_og(dst):
    """Imagen de vista previa para el enlace del catálogo completo."""
    im = Image.new("RGB", (1200, 630), "#ffffff")
    logo = Image.open(ROOT / "assets" / "logo.png").convert("RGBA").resize((430, 430), Image.LANCZOS)
    im.paste(logo, (385, 40), logo)
    d = ImageDraw.Draw(im)
    try:
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 44)
    except OSError:
        f2 = ImageFont.load_default()
    d.rectangle([0, 0, 1200, 14], fill="#111111")
    d.text((600, 530), "Carteras y bolsos en Santa Cruz, Bolivia", font=f2, fill="#111111", anchor="mm")
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "JPEG", quality=88)


def pagina(titulo, desc, url, og_img, cuerpo, prof=""):
    return f"""<!DOCTYPE html>
<html lang="es-BO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(NOMBRE)}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(og_img)}">
<meta property="og:locale" content="es_BO">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prof}assets/icon.png">
<link rel="apple-touch-icon" href="{prof}assets/icon.png">
<link rel="stylesheet" href="{prof}assets/style.css">
</head>
<body>
<header class="top"><a href="{prof or './'}"><img class="logo" src="{prof}assets/logo.png" alt="Gatinga Carteras" width="120" height="120"></a>
<p class="tag">{e(LEMA)}</p></header>
{cuerpo}
<footer>{e(NOMBRE)} · Santa Cruz de la Sierra (Radial 26) · WhatsApp 78422940 · Envíos y delivery<br><a href="https://www.instagram.com/gatingacarteras/">Instagram @gatingacarteras</a></footer>
</body>
</html>
"""


def main():
    bags = json.loads(DATA.read_text(encoding="utf-8"))
    slugs = [b["slug"] for b in bags]
    if len(slugs) != len(set(slugs)):
        sys.exit("Hay slugs repetidos en carteras.json")

    for carpeta in ("img", "cartera"):
        shutil.rmtree(OUT / carpeta, ignore_errors=True)
    portada_og(OUT / "img" / "portada.jpg")

    tarjetas, urls = [], [f"{BASE_URL}/"]
    for b in bags:
        slug, nombre = b["slug"], b["nombre"]
        vendida = b.get("estado", "disponible") == "vendida"
        precio = precio_txt(b.get("precio"))
        carpeta = FOTOS / slug
        archivos = sorted(p for p in carpeta.iterdir() if p.is_file()) if carpeta.is_dir() else []
        fotos = [p for p in archivos if p.suffix.lower() in IMG_EXT]
        videos = [p for p in archivos if p.suffix.lower() in VID_EXT]
        if not fotos:
            sys.exit(f"La cartera '{slug}' no tiene fotos en {carpeta}")

        medios = []
        for i, f in enumerate(fotos, 1):
            guardar_jpg(f, OUT / "img" / slug / f"{i}.jpg", (1200, 1500))
            medios.append(f'<img src="../../img/{slug}/{i}.jpg" alt="{e(nombre)}, foto {i}"'
                          f'{"" if i == 1 else " loading=lazy"}>')
        for i, v in enumerate(videos, 1):
            dst = OUT / "img" / slug / f"video{i}{v.suffix.lower()}"
            shutil.copyfile(v, dst)
            medios.append(f'<video src="../../img/{slug}/{dst.name}" controls playsinline preload="metadata"></video>')
        guardar_jpg(fotos[0], OUT / "img" / slug / "mini.jpg", None, 78, recortar=(600, 750))
        # Vista previa de WhatsApp: cuadrada y liviana (bajo ~300 KB)
        guardar_jpg(fotos[0], OUT / "img" / slug / "og.jpg", None, 80, recortar=(800, 800))

        url = f"{BASE_URL}/cartera/{slug}/"
        urls.append(url)
        titulo = f"{nombre} · {precio}"
        desc = (b.get("descripcion") or "Pieza única. Escríbenos por WhatsApp para consultar.").strip()
        if vendida:
            acciones = (f'<div class="soldbox"><strong>Esta cartera ya se vendió.</strong><br>'
                        f'Tenemos más modelos disponibles.</div>'
                        f'<div class="actions"><a class="btn" href="../../">Ver carteras disponibles</a></div>')
        else:
            msg = f"Hola, me interesa esta cartera: {nombre} ({precio})\n{url}"
            acciones = (f'<div class="actions"><a class="btn" href="{e(wa_link(msg))}">{WA_ICON} Pedir por WhatsApp</a>'
                        f'<a class="btn ghost" href="../../">Ver más carteras</a></div>'
                        f'<p class="note">Pieza única. Te confirmamos disponibilidad al instante.</p>')
        marca = f'<p class="tag" style="margin:0 0 .3rem">{e(b["marca"])}</p>' if b.get("marca") else ""
        hint = '<p class="hint">Desliza para ver más fotos</p>' if len(medios) > 1 else ""
        cuerpo = f"""<main><article class="detail">
<div><div class="gallery">{''.join(medios)}</div>{hint}</div>
<div>{marca}<h1>{e(nombre)}</h1><p class="price">{e(precio)}</p>
<p class="desc">{e(desc)}</p>
{acciones}</div>
</article></main>"""
        dst = OUT / "cartera" / slug / "index.html"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(pagina(titulo, desc, url, f"{BASE_URL}/img/{slug}/og.jpg", cuerpo, "../../"), encoding="utf-8")

        if not vendida:
            pnum = b.get("precio") if isinstance(b.get("precio"), (int, float)) else 0
            busca = e(f'{nombre} {b.get("marca", "")} {desc}'.lower())
            tarjetas.append(f'<a class="card" data-p="{pnum:g}" data-t="{busca}" href="cartera/{slug}/"><img src="img/{slug}/mini.jpg" alt="{e(nombre)}" '
                            f'loading="lazy"><div class="info"><p class="name">{e(nombre)}</p>'
                            f'<p class="price">{e(precio)}</p></div></a>')

    saludo = wa_link("Hola, vi el catálogo de Gatinga. ¿Qué carteras tienen disponibles?")
    if tarjetas:
        centro = (f'<p class="intro">Cada cartera es pieza única. Toca la que te guste y escríbenos por WhatsApp.</p>'
                  f'{FILTROS}<div class="grid" id="grid">{"".join(tarjetas)}</div>'
                  f'<p class="intro" id="nada" hidden>No encontramos carteras con ese filtro. Prueba con otro.</p>{SCRIPT}')
    else:
        centro = (f'<div class="empty"><h2 style="margin-top:0">Estamos subiendo las carteras</h2>'
                  f'<p>Muy pronto vas a poder ver aquí todos los modelos. Mientras tanto, escríbenos y te mostramos '
                  f'las disponibles.</p><a class="btn" href="{e(saludo)}">{WA_ICON} Escribir por WhatsApp</a></div>')
    flot = f'<a class="btn float" href="{e(saludo)}" aria-label="Escribir por WhatsApp">{WA_ICON} WhatsApp</a>' if tarjetas else ""
    (OUT / "index.html").write_text(
        pagina(NOMBRE, "Carteras y bolsos en Santa Cruz, Bolivia. Piezas únicas. Mira el catálogo y pide por WhatsApp.",
               f"{BASE_URL}/", f"{BASE_URL}/img/portada.jpg", f"<main>{centro}</main>{flot}"), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{e(u)}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / ".nojekyll").touch()
    disp = len(tarjetas)
    print(f"Listo: {len(bags)} carteras ({disp} disponibles, {len(bags) - disp} vendidas)")


if __name__ == "__main__":
    main()
