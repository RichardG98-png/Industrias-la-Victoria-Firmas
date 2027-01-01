# Industrias La Victoria: página web

Sitio web corporativo de Industrias La Victoria S.A.S. Es HTML, CSS y JavaScript sin dependencias ni compilación: basta con abrir `index.html` o subir la carpeta a cualquier servidor.

- `index.html`: contenido
- `assets/css/estilos.css`: estilos; colores y medidas al inicio del archivo
- `assets/js/sitio.js`: menú, apariciones, lista de productos y prueba de etiqueta
- `assets/img/logo.svg`: logotipo en vector, trazado desde el archivo de la empresa
- `assets/img/CREDITOS.md`: origen de cada imagen y pendientes por producto

## Imágenes

Cada foto está en AVIF, en varios anchos (`linea-760.avif`, `linea-1300.avif`…), y en WebP como respaldo para navegadores antiguos. El navegador descarga solo la que necesita.

Los productos (`p-<id>`) tienen fondo transparente con su sombra; el color que se ve detrás lo pone la página. Para cambiar una foto, reemplaza todos sus archivos conservando los nombres y la proporción.

## Lista de productos

Cada producto tiene dos partes en `index.html`: una fila en `.lista` (un `<input type="radio">` con el id en `value`) y una ficha `<figure class="ficha" id="f-<id>" data-id="<id>">`. El color va en `--c` en las dos. `clara` es texto blanco y `oscura` es texto negro.

En computador la lista cambia la ficha. En teléfono las fichas se deslizan con el dedo. Sin JavaScript también funciona; para eso, el id debe estar en el bloque «sin JavaScript» de `estilos.css`.

## Prueba de etiqueta (maquila)

El nombre que escribe el visitante se dibuja sobre la etiqueta en su propio navegador. No se envía ni se guarda.

## Movimiento

Las fotos se mueven con el desplazamiento (sección «movimiento» de `estilos.css`). Los navegadores sin soporte muestran la posición final, y quien pide menos movimiento en su dispositivo ve la página quieta.

## Antes de publicar

- Los enlaces con `data-prox` todavía no tienen destino. Pon la dirección en `href` y borra ese atributo.
- Confirma las cifras «+700 colaboradores» y «+8 países»: salen de piezas gráficas de la empresa.
- Las publicaciones de Novedades son de ejemplo. Reemplázalas y borra la línea `<p class="aviso">`.
- En `og:image`, pon la dirección completa de la imagen con el dominio definitivo, para que se vea al compartir el enlace.
