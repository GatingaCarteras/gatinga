#!/usr/bin/env python3
"""Agrega una cartera nueva o marca una como vendida.

  python3 agregar.py nueva FOTO "Nombre" PRECIO [--marca M] [--desc D] [--dropbox ID]
  python3 agregar.py vendida SLUG [--dropbox ID]

Guarda en data/dropbox_procesados.json los archivos de Dropbox ya usados, para no repetirlos.
Después hay que ejecutar: python3 build.py
"""
import argparse, json, re, shutil, sys, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "carteras.json"
PROC = ROOT / "data" / "dropbox_procesados.json"

def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("&", "y")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def marcar(dbx, que):
    if not dbx:
        return
    p = json.loads(PROC.read_text(encoding="utf-8")) if PROC.exists() else {}
    p[dbx] = que
    PROC.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")

ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest="cmd", required=True)
n = sub.add_parser("nueva"); n.add_argument("foto"); n.add_argument("nombre"); n.add_argument("precio", type=float)
n.add_argument("--marca", default=""); n.add_argument("--desc", default=""); n.add_argument("--dropbox", default="")
v = sub.add_parser("vendida"); v.add_argument("slug"); v.add_argument("--dropbox", default="")
a = ap.parse_args()
bags = json.loads(DATA.read_text(encoding="utf-8"))
if a.cmd == "nueva":
    precio = int(a.precio) if a.precio == int(a.precio) else a.precio
    base = f"{slugify(a.nombre)}-{precio}"; slug = base; k = 1
    while any(b["slug"] == slug for b in bags):
        k += 1; slug = f"{base}-{k}"
    d = ROOT / "fotos" / slug; d.mkdir(parents=True)
    shutil.copyfile(a.foto, d / "1.jpg")
    bags.append({"slug": slug, "nombre": a.nombre, "precio": precio, "marca": a.marca, "descripcion": a.desc, "estado": "disponible",
                 "agregada": datetime.now(timezone(timedelta(hours=-4))).date().isoformat()})
    marcar(a.dropbox, f"nueva:{slug}")
    print("agregada", slug)
else:
    hit = [b for b in bags if b["slug"] == a.slug]
    if not hit:
        sys.exit(f"No existe la cartera {a.slug}")
    hit[0]["estado"] = "vendida"
    marcar(a.dropbox, f"vendida:{a.slug}")
    print("vendida", a.slug)
DATA.write_text(json.dumps(bags, ensure_ascii=False, indent=1), encoding="utf-8")
