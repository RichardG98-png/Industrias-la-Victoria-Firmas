# Industrias La Victoria: página web

Sitio web corporativo de Industrias La Victoria S.A.S. Es HTML, CSS y JavaScript sin dependencias ni compilación: basta con abrir `index.html` o subir la carpeta a cualquier servidor.

- `index.html`: contenido
- `assets/css/estilos.css`: estilos; colores y medidas al inicio del archivo
- `assets/js/sitio.js`: menú, productos, etiqueta de maquila, filtro de novedades, contacto y entradas al bajar
- `assets/img/CREDITOS.md`: origen y licencia de cada fotografía

## Movimiento al bajar

- **Entradas**: el atributo `data-entra` en el HTML (`titular`, `leve`, `sube`, `derecha`, `cortina`, `llena`) hace que un elemento aparezca una vez. Para quitar una, borra el atributo.
- **Ligado al scroll**: fotos, ondas, envase y burbujas, en la sección «Movimiento al bajar» de `estilos.css`. Los navegadores sin soporte muestran la posición final.
- Dentro de lo que se mueve, usa `overflow:clip` y no `overflow:hidden`: `hidden` anula el efecto.
- Quien pide menos movimiento en su dispositivo ve la página sin animaciones.

## Antes de publicar

- Los enlaces con `data-pendiente` todavía no tienen destino. Pon la dirección en `href` y borra ese atributo.
- Las publicaciones de Novedades son de ejemplo. Reemplázalas y borra la línea `.novedades__nota`.
