# DJI Mavic 4 Pro: implementación de referencia

Reconstrucción de aficionado hecha con Blender a partir de especificaciones
públicas, el manual oficial, fotografías del expediente de la FCC y fotografía de
producto. Es el ejemplo terminado de la tubería 3D de este repositorio.

![Render final del Mavic 4 Pro](renders/final_3q_white.png)

## Abrir e inspeccionar

- **Visor 3D (español):** `viewer/es/mavic4-visor.html`, un único HTML sin
  conexión. Ábrelo en Chrome o Chromium después de clonar. **En vivo:**
  [visor en GitHub Pages](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/es/mavic4-visor.html).
  **Inglés:** `viewer/mavic4-visor.html`, también
  [en vivo](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html).
- **Escena de Blender:** `blender/mavic4-pro.blend` (601.424 bytes, Blender 5.2.3
  LTS).
- **Exportación GLB:** `export/mavic4-pro.glb` (2.079.440 bytes).
- **Renders finales:** `renders/final_*` y la hoja de seis vistas
  `renders/final-six-views.jpg`.
- **Vídeo:** [demostración de 12,4 s](../../media/mavic4-demo.es.mp4) y
  [vista previa GIF](../../media/mavic4-demo.gif). La versión inglesa está en
  `media/mavic4-demo.mp4`.
- **QA:** `qa/README.md`, `qa/glb-validation.txt`, `qa/measurements.txt` y
  `qa/viewer-test.json`.
- **Fuentes:** `sources/SOURCES.es.md` (español) y `sources/SOURCES.md` (inglés).
- **Entrega original:** [la petición original y sus archivos](original/README.md),
  con `LEEME.md`, `FUENTES.md` y la copia `mavic4-simulador.html`.
- **Notas del visor:** `viewer/README.md`. **Reconstrucción:**
  `blender/build_v0.py`, `blender/export_glb.py`, `blender/render_final.py` y
  `viewer/tools/build.mjs`.

## Evidencia

- La reimportación del GLB da 216 objetos, 209 mallas, 7 empties, 73.580
  triángulos y 25 materiales. Los rigs y piezas con nombre obligatorios están.
  Límites del GLB con hélices: 604,6 x 527,5 x 143,7 mm.
- El cuerpo sin hélices mide 392,0 x 329,5 x 135,4 mm (X ancho, Y largo, Z alto).
  DJI declara 390,5 x 328,7 x 135,2 mm para el dron desplegado sin hélices. Las
  diferencias son 1,5, 0,8 y 0,2 mm. El modelo no es un CAD oficial y el interior
  está simplificado.
- La prueba de navegador sobre el archivo sin conexión cargó 217 nodos, 209
  mallas, 73.580 triángulos, 25 materiales, 53 piezas interiores, 92 objetivos de
  transparencia y 5 grupos de despiece sin errores de página. Mira `qa/` para la
  evidencia completa.

## Puntos destacados del visor

El visor ofrece seis cámaras, rayos X, un despiece suave al 100 %, controles de
los ejes del gimbal y de las hélices, botón de reinicio y giro automático de
cámara. Funciona desde `file://` sin red. El visor es el mismo objeto, no una
animación pregrabada.

El vídeo de demostración usa una fotografía de referencia CC BY 4.0 de Hayden
Soloviev antes del despiece en vivo. Mira `sources/SOURCES.es.md` y
`CREDITS.md` en la raíz.

## Repetir las comprobaciones

Desde esta carpeta en Windows:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python blender\validate_glb.py
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b blender\mavic4-pro.blend --python blender\measure_model.py
python blender\make_views_sheet.py

cd viewer
pnpm install
pnpm test
```

Los scripts de construcción esperan Blender abierto con el complemento MCP, o
Blender sin interfaz para los scripts de validación. `scripts/blender_bridge.py`
de la skill es la forma soportada de manejar la interfaz viva de Blender.

## Límites y derechos

- No es un escaneo fotogramétrico. No hay texturas reales, desgaste ni detalle de
  tejido.
- Las piezas interiores están simplificadas. No sirven como guía de reparación ni
  para imprimir piezas que soporten carga.
- No hay articulación de plegado de brazos. Las dimensiones validadas son las del
  dron desplegado según las notas de fuentes.
- El visor no tiene física de vuelo, modelo de gas ni gestión de colisiones.
- Es un estudio de aficionado independiente, sin afiliación ni respaldo de DJI.
  DJI, Mavic, Hasselblad y el diseño del producto pertenecen a sus dueños. El
  modelo incluye las marcas como parte de la reconstrucción. Quítalas antes de
  cualquier uso comercial o pide permiso.
- La fotografía de referencia incluida es CC BY 4.0 con atribución. Las demás
  imágenes y manuales de referencia no se redistribuyen. Mira
  `sources/SOURCES.es.md` y `THIRD_PARTY_NOTICES.md` en la raíz.
- Los límites completos y los comandos de prueba están en `qa/`. La lista de
  fuentes original en español es `sources/SOURCES.es.md`. El visor en español es
  `viewer/es/mavic4-visor.html`.

Este ejemplo se construyó antes de empaquetar la skill pública
`model-anything-3d`. Es la implementación de referencia y el objetivo de
regresión de la tubería.
