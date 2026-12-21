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
PIXEL_ID = "4278469615777506"  # Meta Pixel (dataset) de Gatinga
NOMBRE = "Gatinga Carteras"
LEMA = "Carteras y bolsos · Desde 2022 · Santa Cruz, Bolivia"
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VID_EXT = {".mp4", ".mov", ".webm"}

WA_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2C6.5 2 2 6 2 11c0 2 .8 3.9 2.1 5.4L3 22l5.8-1.7'
           'c1 .3 2.1.5 3.2.5 5.5 0 10-4 10-9s-4.5-9-10-9z"/></svg>')


FILTROS = """<div class="filters">
<input id="q" type="search" placeholder="Busca por marca, color o estilo" aria-label="Buscar carteras">
<div class="chips" id="chips">
<button data-min="0" data-max="999999" data-new="1" class="nuevas" id="nuevas" hidden>✨ Nuevas</button>
<button data-min="0" data-max="999999" class="on">Todas</button>
<button data-min="0" data-max="99">40 a 99 Bs</button>
<button data-min="100" data-max="499">100 a 499 Bs</button>
<button data-min="500" data-max="999">500 a 999 Bs</button>
<button data-min="1000" data-max="999999">Especiales</button>
</div>
<div class="chips" id="marcas">__MARCAS__</div>
<p class="count" id="count"></p></div>"""

SCRIPT = r"""<script>
(function(){var q=document.getElementById('q'),chips=document.getElementById('chips'),marcas=document.getElementById('marcas'),
cards=[].slice.call(document.querySelectorAll('#grid .card')),min=0,max=999999,marca='',soloN=false,nn=0,bn=document.getElementById('nuevas'),
n=function(s){return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')};
cards.forEach(function(c){c._t=n(c.dataset.t);c._p=+c.dataset.p;c._m=c.dataset.m;var a=c.dataset.a,d=a?Date.now()-Date.parse(a+'T00:00:00-04:00'):-1;c._n=d>=0&&d<7*864e5;if(c._n){nn++;c.classList.add('nueva')}});
if(nn){bn.hidden=false;bn.textContent='✨ Nuevas ('+nn+')'}
function go(){var t=n(q.value).split(/\s+/).filter(Boolean),k=0;cards.forEach(function(c){var ok=c._p>=min&&c._p<=max&&(!soloN||c._n)&&(!marca||c._m==marca)&&t.every(function(w){return c._t.indexOf(w)>-1});c.hidden=!ok;if(ok)k++});
document.getElementById('count').textContent=k+(k==1?' cartera':' carteras');document.getElementById('nada').hidden=k>0}
q.addEventListener('input',go);
chips.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;
[].forEach.call(chips.children,function(x){x.classList.remove('on')});b.classList.add('on');min=+b.dataset.min;max=+b.dataset.max;soloN=b.dataset.new==='1';go()});
marcas.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;var ya=b.classList.contains('on');
[].forEach.call(marcas.children,function(x){x.classList.remove('on')});marca=ya?'':b.dataset.m;if(!ya)b.classList.add('on');go()});go()})();
</script>""".replace("\\\\", "\\")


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
    im = Image.new("RGB", (1200, 630), "#f7a8c4")
    logo = Image.open(ROOT / "assets" / "logo.png").convert("RGBA").resize((430, 430), Image.LANCZOS)
    im.paste(logo, (385, 40), logo)
    d = ImageDraw.Draw(im)
    try:
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 44)
    except OSError:
        f2 = ImageFont.load_default()
    d.rectangle([0, 0, 1200, 14], fill="#000000")
    d.text((600, 530), "Carteras desde 40 Bs en Santa Cruz", font=f2, fill="#000000", anchor="mm")
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "JPEG", quality=88)


FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,500;0,6..96,600;1,6..96,500;1,6..96,600'
           '&family=Jost:wght@400;500;600&display=swap" rel="stylesheet">')


def pagina(titulo, desc, url, og_img, cuerpo, prof="", cabecera=None, evento=None):
    if cabecera is None:
        cabecera = (f'<a class="barra" href="{prof or "./"}"><img src="{prof}assets/logo.png" alt="" width="46" height="46">'
                    f'<span>{e(NOMBRE)}</span></a>')
    og_w, og_h = (1200, 630) if og_img.endswith("portada-wa.jpg") else (800, 800)
    ev = json.dumps(evento or {}, ensure_ascii=False)
    ver = f"fbq('track','ViewContent',{ev});" if evento else ""
    pixel = ("<!-- Meta Pixel -->\n<script>\n!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?"
             "n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';"
             "n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}"
             "(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');\n"
             f"fbq('init','{PIXEL_ID}');fbq('track','PageView');{ver}\n</script>")
    nopixel = (f'<noscript><img height="1" width="1" style="display:none" alt="" '
               f'src="https://www.facebook.com/tr?id={PIXEL_ID}&amp;ev=PageView&amp;noscript=1"></noscript>')
    # Al tocar WhatsApp: evento "Contact" para Meta, y si la visita vino de un anuncio (utm_source en el enlace)
    # se agrega una línea al mensaje para que Fabiola lo vea.
    seguimiento = ("<script>\n(function(){var s='';try{var q=new URLSearchParams(location.search);"
                   "if(q.get('utm_source'))sessionStorage.setItem('gat_src',q.get('utm_source'));"
                   "s=sessionStorage.getItem('gat_src')||''}catch(e){}\n"
                   "[].forEach.call(document.querySelectorAll('a[href^=\"https://wa.me/\"]'),function(a){"
                   "if(s&&a.href.indexOf('text=')>-1)a.href+=encodeURIComponent('\\n(Vengo del anuncio)');"
                   f"a.addEventListener('click',function(){{if(window.fbq)fbq('track','Contact',{ev})}})}})}})();\n</script>")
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
<meta property="og:image:width" content="{og_w}">
<meta property="og:image:height" content="{og_h}">
<meta property="og:locale" content="es_BO">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f7a8c4">
<meta name="color-scheme" content="only light">
<link rel="icon" href="{prof}assets/icon.png">
<link rel="apple-touch-icon" href="{prof}assets/icon.png">
{FUENTES}
<link rel="stylesheet" href="{prof}assets/style.css">
{pixel}
</head>
<body>
{nopixel}
{cabecera}
{cuerpo}
<footer><p class="firma">{e(NOMBRE)}</p>
<p>Más de 9.000 clientas felices desde 2022.</p>
<p>Santa Cruz de la Sierra, Radial 26. Envíos y delivery.</p>
<p>WhatsApp <a href="https://wa.me/{WHATSAPP}">78422940</a> y en Instagram <a href="https://www.instagram.com/gatingacarteras/">@gatingacarteras</a></p></footer>
{seguimiento}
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

    tarjetas, urls = [], [f"{BASE_URL}/"]
    destacadas = []
    conteo = {}
    for b in sorted(bags, key=lambda x: -(x.get("precio") or 0) if isinstance(x.get("precio"), (int, float)) else 0):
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
        marca = f'<p class="marca">{e(b["marca"])}</p>' if b.get("marca") else ""
        hint = '<p class="hint">Desliza para ver más fotos</p>' if len(medios) > 1 else ""
        cuerpo = f"""<main><article class="detail">
<div><div class="gallery">{''.join(medios)}</div>{hint}</div>
<div>{marca}<h1>{e(nombre)}</h1><p class="price">{e(precio)}</p>
<p class="desc">{e(desc)}</p>
{acciones}</div>
</article></main>"""
        dst = OUT / "cartera" / slug / "index.html"
        dst.parent.mkdir(parents=True, exist_ok=True)
        evento = None
        if not vendida and isinstance(b.get("precio"), (int, float)):
            evento = {"content_ids": [slug], "content_type": "product", "content_name": nombre,
                      "value": b["precio"], "currency": "BOB"}
        dst.write_text(pagina(titulo, desc, url, f"{BASE_URL}/img/{slug}/og.jpg", cuerpo, "../../", evento=evento), encoding="utf-8")

        if not vendida:
            pnum = b.get("precio") if isinstance(b.get("precio"), (int, float)) else 0
            busca = e(f'{nombre} {b.get("marca", "")} {desc}'.lower())
            m = b.get("marca") or ""
            if m:
                conteo[m] = conteo.get(m, 0) + 1
                if m not in [d[0] for d in destacadas] and len(destacadas) < 3:
                    destacadas.append((m, slug, nombre))
            pm = f'<p class="marca">{e(m)}</p>' if m else ""
            ag = b.get("agregada") or ""
            da = f' data-a="{e(ag)}"' if ag else ""
            tarjetas.append(f'<a class="card" data-p="{pnum:g}" data-m="{e(m)}" data-t="{busca}"{da} href="cartera/{slug}/">'
                            f'<img src="img/{slug}/mini.jpg" alt="{e(nombre)}" loading="lazy" width="600" height="750">'
                            f'<div class="info">{pm}<p class="name">{e(nombre)}</p>'
                            f'<p class="price">{e(precio)}</p></div></a>')

    saludo = wa_link("Hola, vi el catálogo de Gatinga. ¿Qué carteras tienen disponibles?")
    if tarjetas:
        top = sorted(conteo.items(), key=lambda kv: -kv[1])
        marcas = "".join(f'<button data-m="{e(m)}">{e(m)}</button>' for m, k in top if k >= 2)
        centro = (f'<h2 class="titulo" id="catalogo">Elige la tuya</h2>'
                  f'<p class="intro">Toca la que te guste y pídela por WhatsApp. Te respondemos al momento.</p>'
                  f'{FILTROS.replace("__MARCAS__", marcas)}<div class="grid" id="grid">{"".join(tarjetas)}</div>'
                  f'<p class="intro" id="nada" hidden>No hay carteras con ese filtro. Prueba con otro.</p>{SCRIPT}')
        nombres = [m for m, _ in top[:4]]
        lista = ", ".join(nombres[:-1]) + " y " + nombres[-1] if len(nombres) > 1 else "".join(nombres)
        arcos = "".join(f'<a href="cartera/{sl}/"><img src="img/{sl}/mini.jpg" alt="{e(nm)}" width="600" height="750"></a>'
                        for _, sl, nm in destacadas)
        cabecera = (f'<header class="hero"><img class="sello" src="assets/logo.png" alt="{e(NOMBRE)}" width="104" height="104">'
                    f'<h1><b>Desde 40 Bs</b>tu próxima cartera ya está en Santa Cruz</h1>'
                    f'<p class="confianza"><b>+9.000</b><span><i class="est"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg></i>clientas felices<small>con Gatinga desde 2022</small></span></p>'
                    f'<p>También {e(lista)}. Cada una es pieza única: la que te gusta hoy, mañana puede ser de otra.</p>'
                    f'<a class="ir" href="#catalogo">Ver las {len(tarjetas)} carteras</a>'
                    f'<div class="arcos">{arcos}</div></header><div class="tras-hero"></div>')
    else:
        centro = (f'<div class="empty"><h2 style="margin-top:0">Estamos subiendo las carteras</h2>'
                  f'<p>Muy pronto vas a poder ver aquí todos los modelos. Mientras tanto, escríbenos y te mostramos '
                  f'las disponibles.</p><a class="btn" href="{e(saludo)}">{WA_ICON} Escribir por WhatsApp</a></div>')
        cabecera = None
    flot = f'<a class="btn float" href="{e(saludo)}" aria-label="Escribir por WhatsApp">{WA_ICON} WhatsApp</a>' if tarjetas else ""
    (OUT / "index.html").write_text(
        pagina(NOMBRE, "Carteras y bolsos desde 40 Bs en Santa Cruz, Bolivia. Piezas únicas. Mira el catálogo y pide por WhatsApp.",
               f"{BASE_URL}/", f"{BASE_URL}/assets/portada-wa.jpg", f"<main>{centro}</main>{flot}", cabecera=cabecera), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{e(u)}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / ".nojekyll").touch()
    disp = len(tarjetas)
    print(f"Listo: {len(bags)} carteras ({disp} disponibles, {len(bags) - disp} vendidas)")


if __name__ == "__main__":
    main()
