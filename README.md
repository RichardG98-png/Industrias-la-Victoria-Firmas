# Industrias La Victoria: página web

Sitio web corporativo de Industrias La Victoria S.A.S. Es HTML, CSS y JavaScript sin dependencias ni compilación: basta con abrir `index.html` o subir la carpeta a cualquier servidor.

- `index.html`: contenido
- `assets/css/estilos.css`: estilos; colores y medidas al inicio del archivo
- `assets/js/sitio.js`: cabecera, menú, apariciones, vitrina de productos y carrusel de novedades
- `assets/img/logo.svg`: logotipo en vector, trazado desde el archivo de la empresa
- `assets/img/CREDITOS.md`: origen de cada imagen y pendientes por producto

## Imágenes

Cada foto está en AVIF, en varios anchos (`portada-1280.avif`, `portada-1920.avif`…), y en WebP como respaldo para navegadores antiguos. El navegador descarga solo la que necesita. Las que terminan en `-m` son para pantallas verticales.

Para cambiar una foto, reemplaza todos sus archivos conservando los nombres y la proporción.

## Vitrina de productos

Cada producto es un botón `.prod` en `index.html` con su foto (`prod-<id>`), el color de fondo (`data-tono`), la altura relativa (`data-alto`) y el texto alternativo (`data-alt`).

El giro monta la foto sobre un relieve guardado en `sitio.js` (`RELIEVE`). Si el navegador no tiene WebGL 2, se ve la foto normal. Para agregar un producto hay que generar también su relieve; sin él, ese producto no puede girar.

## Movimiento

- **Maquila**: la escena queda fija mientras se baja y el envase en blanco recibe la etiqueta.
- **Portada, líneas, empresa y cierre**: las fotos se asientan con el desplazamiento (sección «movimiento» de `estilos.css`). Los navegadores sin soporte muestran la posición final.
- Quien pide menos movimiento en su dispositivo ve la página quieta.

## Antes de publicar

- Los enlaces con `data-pendiente` todavía no tienen destino. Pon la dirección en `href` y borra ese atributo.
- Las publicaciones de Novedades son de ejemplo. Reemplázalas y borra la línea `<p class="aviso-ej">`.
- En `og:image`, pon la dirección completa de la imagen con el dominio definitivo, para que se vea al compartir el enlace.
