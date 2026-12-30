# Industrias La Victoria: página web

Sitio web corporativo de Industrias La Victoria S.A.S. Es HTML, CSS y JavaScript sin dependencias ni compilación: basta con abrir `index.html` o subir la carpeta a cualquier servidor.

- `index.html`: contenido
- `assets/css/estilos.css`: estilos; colores y medidas al inicio del archivo
- `assets/js/sitio.js`: cabecera, menú, apariciones al bajar y comparador de maquila
- `assets/img/logo.svg`: logotipo en vector, trazado desde el archivo de la empresa
- `assets/img/CREDITOS.md`: origen de cada imagen y pendientes por producto

## Imágenes de producto

Las imágenes `escena-*` y `nicho-*` son composiciones de estudio hechas en 3D con las fotografías reales de los envases. Para cambiar una, reemplaza el archivo conservando el nombre y la proporción:

| Archivos | Medida |
|---|---|
| `nicho-*` | 880 × 1229 |
| `escena-ropa` / `escena-ropa-m` (celular) | 2400 × 838 / 1100 × 768 |
| `escena-hogar`, `escena-personal` | 1400 × 978 |
| `escena-portada` / `escena-portada-m` | 2400 × 1300 / 1080 × 1534 |
| `escena-envases` y `escena-terminados` | 2200 × 968, con los envases en la misma posición |
| `escena-cierre` / `escena-cierre-m` | 2000 × 920 / 1001 × 1151 |

## Movimiento

- **Maquila**: la escena queda fija mientras se baja y los envases en blanco reciben su etiqueta. También se puede arrastrar o mover con las flechas del teclado.
- **Nichos, fotos y cierre**: se asientan al entrar en pantalla (sección «Movimiento» de `estilos.css`). Los navegadores sin soporte muestran la posición final.
- Dentro de lo que se mueve, usa `overflow:clip` y no `overflow:hidden`: `hidden` anula el efecto.
- Quien pide menos movimiento en su dispositivo ve la página quieta.

## Antes de publicar

- Los enlaces con `data-pendiente` todavía no tienen destino. Pon la dirección en `href` y borra ese atributo.
- Las publicaciones de Novedades son de ejemplo. Reemplázalas y borra la línea `<p class="aviso marco">`.
