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
