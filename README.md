# Cielo Verde · Página web

Página de Cielo Verde, finca orgánica en Escazú que vende cada domingo en Coco Sunday Market.
Es un solo archivo, `index.html`, en español e inglés.

## Cómo poner las fotos

Guarde cada foto en la carpeta `img/` con estos nombres exactos. La página la muestra sola en su lugar:

| Archivo | Qué foto va |
|---|---|
| `img/puesto-feria.jpg` | El puesto en la feria, lleno de productos (portada) |
| `img/fundadores.jpg` | Sujeilly y Sebastian en la finca o la feria |
| `img/finca-1.jpg` | Cultivos en la finca |
| `img/finca-2.jpg` | Cosecha o manos con verduras |
| `img/finca-3.jpg` | Productos de cerca (hongos, lechugas, hierbas) |
| `img/feria.jpg` | Cielo Verde en Coco Sunday Market |
| `img/sello-bandera-azul.jpg` | Sello Bandera Azul Ecológica |
| `img/sello-tico-bpa.jpg` | Sello Tico-BPA |

## Precios

Los productos y precios están en la lista `categorias`, al final de `index.html`.

## Ilustraciones de los productos

Están en `img/productos/` (una por producto, formato WebP, fondo blanco).
Se generan con código, sin servicios externos:

```bash
python3 tools/ilustraciones.py   # dibuja los SVG
node tools/hoja_contacto.js      # hoja con todas, para revisar (capturas/ilustraciones.png)
node tools/exportar.js           # convierte a PNG; luego a WebP (ver comentario en el archivo)
```

## Lista de verificación para publicar

| # | Punto | Estado |
|---|---|---|
| 1 | Política de privacidad | `privacidad.html` (español e inglés, Ley N.º 8968) |
| 2 | Términos y condiciones | `terminos.html` |
| 3 | API y secretos | El sitio no usa claves. `.gitignore` bloquea `.env` y similares |
| 4 | Forzar HTTPS | Redirección en `js/comun.js` + `upgrade-insecure-requests`. Al activar GitHub Pages, marcar **Enforce HTTPS** |
| 5 | Aviso de cookies | `js/comun.js`. Solo aparece cuando se configura Google Analytics |
| 6 | Metadescripciones | En todas las páginas |
| 7 | Vista previa al compartir | Open Graph + `img/og-image.jpg` (1200×630) |
| 8 | Favicon | `favicon.ico`, `img/favicon-32.png`, `img/apple-touch-icon.png`, `site.webmanifest` |
| 9 | Sitemap y robots | `sitemap.xml`, `robots.txt` |
| 10 | Textos ALT | Todas las imágenes |
| 11 | Imágenes comprimidas | WebP; productos a 200 px (≈4 KB c/u) |
| 12 | Velocidad | Carga inicial ≈60 KB; productos con carga diferida |
| 13 | Contraste | Revisado con `tools/revisar.js` (WCAG AA) |
| 14 | Móvil | Sin desbordes desde 320 px |
| 15 | Página 404 | `404.html` |
| 16 | Enlaces rotos | Revisados con `tools/revisar.js` |
| 17 | Validar formularios | Formulario de pedido rápido con validación |
| 18 | Anti-spam | Campo trampa + tiempo mínimo; sin correos expuestos |
| 19 | Google Analytics 4 | Listo en `js/comun.js`: falta poner el ID `G-…` en `GA_ID` |
| 20 | Llamado a la acción | “Pedir por WhatsApp” en portada, barra fija y formulario |

La dirección del sitio está configurada como `https://anasofqzz-commits.github.io/Cielo-Verde/`
(en `index.html`, `sitemap.xml`, `robots.txt` y las páginas legales). Si se usa un dominio propio, cambiarla ahí.

Para revisar todo de nuevo: `(cd .. && python3 -m http.server 8765) &` y luego `node tools/revisar.js`.
