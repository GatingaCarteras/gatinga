# Gatinga Carteras: catálogo

Sitio estático publicado con GitHub Pages en https://gatingacarteras.github.io/gatinga/

## Cómo agregar una cartera
1. Poner las fotos (y videos) originales en `fotos/<slug>/` (la primera foto por nombre es la principal).
2. Agregar la cartera en `data/carteras.json`:
   `{"slug": "bolso-verde", "nombre": "Bolso verde", "precio": 40, "marca": "", "descripcion": "", "estado": "disponible"}`
3. Ejecutar `python3 build.py` y subir los cambios.

Para marcar una vendida: `"estado": "vendida"`. Su página sigue existiendo (los enlaces viejos no se rompen) pero sale del catálogo.
