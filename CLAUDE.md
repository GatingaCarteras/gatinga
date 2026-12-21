# Gatinga Carteras catalog: how to maintain it

Static catalog for Fabiola's handbag business, published with GitHub Pages from `main` (root) at
https://gatingacarteras.github.io/gatinga/. Owner contact: Fish (Heikki). All customer-facing text is
Bolivian / Latin American Spanish. Never use em-dashes anywhere.

## Files
- `data/carteras.json`: the bags (slug, nombre, precio, marca, descripcion, estado, agregada). `agregada` is the date
  the bag was added (set by `agregar.py`). The catalog shows a "Nuevas" filter and a "Nueva" badge for available bags
  added in the last 7 days; the browser works this out from the date, so it expires without a rebuild.
- `fotos/<slug>/1.jpg`: original photo(s). `build.py` regenerates `index.html`, `cartera/`, `img/`, `sitemap.xml`.
- `agregar.py`: add a new bag or mark one sold. Also records processed Dropbox file ids in
  `data/dropbox_procesados.json`.
- `portada.py`: rebuilds the WhatsApp link preview collage (`assets/portada-wa.jpg`). Only rerun if one of its
  eight bags sells.

## Daily Dropbox sync (Fabiola's Dropbox, via the Dropbox connector)
Folders: `/Nuevos carteras` (photos of new bags) and `/Vendidos` (screenshots or photos of sold bags).
Never move, rename or delete anything in Dropbox. Skip every file whose id is already a key in
`data/dropbox_procesados.json`.

For each unprocessed file: get a temporary link with the Dropbox `download_link` tool, download it with curl
into a scratch folder outside the repo (host `*.dropboxusercontent.com` must be an allowed domain), and LOOK at
the image with the Read tool.

New bag (`/Nuevos carteras`):
- Price = the number on the sticker in the photo ("50bs" means 50). If there is no readable price, do not
  publish it; list it in the final report for Fish.
- Name = short Spanish description, type + color + one feature ("Bandolera fucsia con hebillas").
- Brand: only when the bag or sticker clearly shows a mid-range brand (Coach, Michael Kors, Guess, Aldo...).
  Never name luxury brands (Louis Vuitton, Gucci, Chanel, Balenciaga, Dior...) on look-alike bags; describe
  them generically with no brand.
- Sticker notes go in the description ("Cuero.", "Nueva."). "C/detalle" becomes
  "Tiene un detalle. Pídenos fotos por WhatsApp."
- Several photos that are clearly the same bag = one bag: add with the first, then copy the others into
  `fotos/<slug>/` as `2.jpg`, `3.jpg`, and record their ids in `dropbox_procesados.json` too.
- `python3 agregar.py nueva FOTO "Nombre" PRECIO [--marca M] [--desc D] --dropbox ID`

Sold bag (`/Vendidos`):
- A website screenshot shows the name and price: find that slug in `data/carteras.json`.
- A plain photo: match it visually against `fotos/*/1.jpg` (same bag, same sticker price).
- Only mark sold when the match is certain. If unsure, do not guess; report it to Fish.
- `python3 agregar.py vendida SLUG --dropbox ID`

Then: `python3 build.py`, check the count it prints, commit and push to `main`
(`git -c push.negotiate=true push origin main`). If nothing new was found, change nothing and push nothing.

Final report (short, for Fish): bags added (name, price), bags marked sold, and anything skipped and why.
