# model-anything-3d

**Convierte una petición escrita en lenguaje normal en un paquete 3D con referencias reales.**

![Demostración del despiece 3D](media/mavic4-demo.gif)

**Demostración en vivo (visor HTML):** [mavic4-visor.html](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html)

[Ver el vídeo de 12,4 s con la fotografía de referencia](media/mavic4-demo.es.mp4) ·
[Ejemplo Mavic 4 Pro](examples/mavic-4-pro/README.es.md) ·
[Tutorial](docs/es/tutorial.md) ·
[English](README.md)

Pide un objeto a tu agente. Por ejemplo:

> Quiero un iPhone 18.

La skill instala las herramientas si faltan, investiga el objeto, lo construye
en Blender mediante MCP, valida el GLB, genera los renders finales, crea un visor
Three.js sin conexión cuando el objeto tiene una historia útil de rayos X o
despiece y te devuelve una tarjeta de entrega breve y honesta. Recibes un `.blend`
y un `.glb` reales, no una imagen ni una malla de texto.

El ejemplo resuelto es un DJI Mavic 4 Pro reconstruido con fotografías públicas,
el manual y expedientes de la FCC. Tiene un gimbal de tres cámaras, rigs de
hélices móviles, rayos X, vista de despiece y dimensiones medidas.

## La petición que originó este repositorio

Pedí a la skill un modelo 3D del DJI Mavic 4 Pro. Esta skill me dio el paquete
original completo:

- `mavic4-visor.html`: el visor 3D sin conexión, en vivo
  [aquí](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html)
- `mavic4-simulador.html`: la copia en el proyecto antiguo del simulador,
  archivada en
  [original/mavic4-simulador.html](examples/mavic-4-pro/original/mavic4-simulador.html)
- `mavic4-pro.blend`: el modelo de Blender
- `mavic4-pro.glb`: la exportación GLB
- `final-six-views.jpg`: la hoja de las seis vistas
- `LEEME.md`: el resumen original completo, archivado en
  [original/LEEME.md](examples/mavic-4-pro/original/LEEME.md)
- `FUENTES.md`: las fuentes originales, archivadas en
  [original/FUENTES.md](examples/mavic-4-pro/original/FUENTES.md)

Son los archivos que produjo la skill para esa petición. Los originales en
español están en la [carpeta de entrega original](examples/mavic-4-pro/original/README.md).
La documentación, el visor y la skill de este repositorio son la versión
actualizada en inglés, con el espejo en español al lado.

## Fotografía de referencia → reconstrucción 3D

![Fotografía de referencia junto a la reconstrucción 3D](media/reference-vs-model.jpg)

Fotografía de referencia: "DJI Mavic 4 Pro Drone in Flight Napeague New York" de
Hayden Soloviev, CC BY 4.0, vía
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:DJI_Mavic_4_Pro_Drone_in_Flight_Napeague_New_York.jpg).
El modelo 3D es una reconstrucción propia. No se reclama afiliación con DJI.

## Qué recibes

- **Investigación:** una lista de fuentes específica del objeto con dimensiones
  oficiales, medidas derivadas de fotos y valores supuestos etiquetados por
  separado.
- **Proyecto de Blender:** un script de construcción reproducible y un `.blend`
  guardado.
- **Exportación GLB:** validada mediante reimportación, con rigs, materiales y
  límites informados.
- **Renders finales:** 3/4, frente, detrás, lado, arriba y abajo.
- **Comparativa:** los renders revisados contra referencias reales. La hoja de
  comparación se construye cuando se aportan imágenes de referencia con licencia.
- **Visor:** opcional, un único HTML sin conexión con rayos X, despiece, cámaras
  predefinidas y controles de las piezas móviles.
- **QA y tarjeta de entrega:** qué se pidió, qué existe, la evidencia y qué es
  aproximado o no está verificado.
- **Seguridad para objetos no publicados:** un producto futuro como "iPhone 18"
  se etiqueta como especulativo. No se inventa ninguna especificación oficial.

## Inicio rápido

### Requisitos

- Windows 10/11, o macOS/Linux.
- Acceso a internet, Git y permiso para instalar software.
- Un binario de Chrome o Chromium solo hace falta para las pruebas de navegador
  del visor. Si falta, instala el navegador de Playwright con
  `pnpm dlx playwright install chromium`.

El instalador se encarga de Python, uv, Blender, Node.js, pnpm, MCP for Blender
y GPT-Researcher. Blender y MCP for Blender se descargan de sus fuentes oficiales,
no se empaquetan en este repositorio.

### Windows

```powershell
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
powershell -ExecutionPolicy Bypass -File install.ps1
```

Añade `-Spanish` para instalar también la skill en español. El instalador copia
la skill en cada carpeta que detecta (`.dsh`, `.claude`, `.codex`, `.opencode`,
`.config\opencode`) y ejecuta `scripts\bootstrap.ps1`.

### macOS y Linux

```bash
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
chmod +x install.sh
./install.sh
```

Añade `--spanish` para instalar también la skill en español. El instalador
detecta las mismas carpetas habituales y ejecuta `scripts/bootstrap.sh`.

### Después

1. Reinicia la aplicación de tu agente para que descubra la skill nueva.
2. Pide **"Quiero un iPhone 18"** o cualquier otro objeto.
3. Si el objeto es ambiguo, responde a una pregunta corta de aclaración.
4. Mira primero los archivos `renders/final_*` y el visor. El `.blend` y el `.glb`
   son la fuente de verdad.

La skill se llama `model-anything-3d`. También se activa con peticiones como
"modela esta cafetera en 3D" o "recrea esta máquina en 3D".

### Instalación manual

Copia `skill/model-anything-3d/` en la carpeta de skills de tu agente y ejecuta
el bootstrap desde la carpeta instalada:

- Windows: `powershell -ExecutionPolicy Bypass -File scripts\bootstrap.ps1`
- macOS/Linux: `bash scripts/bootstrap.sh`

Para usar la skill en otro host, apunta el host al `SKILL.md` generado y ejecuta
el puente con el intérprete de Python que proporcione ese host.

## Cómo se procesa una petición

1. **Entender el objeto.** La skill pregunta por la variante y el alcance si
   importa. "iPhone 18" puede ser un modelo base, un Pro, un concepto o una
   filtración.
2. **Investigar.** Busca especificaciones oficiales, el manual, fotografía de
   producto, expedientes regulatorios, desmontajes y, en objetos futuros,
   patentes y filtraciones creíbles. Guarda una lista de fuentes y etiqueta cada
   dimensión.
3. **Modelar en Blender.** Mediante MCP construye la silueta, las piezas
   principales, los detalles, los materiales, las piezas interiores y los rigs.
4. **Exportar y validar.** Guarda el `.blend`, exporta un `.glb`, lo reimporta en
   un proceso limpio de Blender y comprueba límites y nodos necesarios.
5. **Renderizar.** Produce las seis vistas finales sobre un estudio blanco.
6. **Visor.** Si aporta, empaqueta un único HTML con el GLB incrustado.
7. **QA.** Escribe la evidencia, compara el resultado con las fotos y declara los
   puntos flojos.
8. **Entregar.** El agente envía una tarjeta de 30 segundos con qué mirar y qué
   falta.

La skill nunca afirma una fuente que no esté en las notas de investigación y
nunca presenta una dimensión supuesta como oficial.

### Objetos no publicados o futuros

Una petición como "iPhone 18" puede no tener especificaciones oficiales. La skill
usa patentes, filtraciones, avistamientos regulatorios y reportes creíbles,
etiqueta el resultado como concepto especulativo y dice qué partes son oficiales
y cuáles son extrapoladas. Si el material es demasiado escaso, pide una foto de
referencia u ofrece la última generación publicada. No inventa cifras de cámara ni
dimensiones.

## Investigación profunda

GPT-Researcher se instala en un entorno gestionado de Python 3.12 en
`~/.model-anything-3d/research/.venv`. La skill usa por defecto las herramientas
de búsqueda web del host. Un informe de investigación independiente se puede
generar con:

```powershell
python scripts\deep_research.py "especificaciones del DJI Mavic 4 Pro" --out sources\DEEP-RESEARCH.md
```

Las claves de proveedor son opcionales para el flujo del host. Para usar
GPT-Researcher con un proveedor de API, copia
`~/.model-anything-3d/.env.example` a `~/.model-anything-3d/.env` y rellena las
claves. No lo subas al repositorio.

La fase de investigación da crédito a los tres proyectos de investigación
profunda seleccionados para esta versión:

- [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) —
  Apache-2.0. Se instala como motor de investigación.
- [langchain-ai/local-deep-researcher](https://github.com/langchain-ai/local-deep-researcher)
  — MIT. Implementación de referencia acreditada.
- [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research)
  — MIT. Implementación de referencia acreditada.

Blender y [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) también
se instalan desde sus fuentes y se acreditan. Los avisos completos están en
[CREDITS.md](CREDITS.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) y
[`licenses/`](licenses/).

## Ejemplo resuelto: DJI Mavic 4 Pro

![Render del Mavic 4 Pro](examples/mavic-4-pro/renders/final_3q_white.png)

- 209 mallas, 73.580 triángulos, 25 materiales y 5 grupos de despiece.
- Cuerpo sin hélices: 392,0 x 329,5 x 135,4 mm, frente a los 390,5 x 328,7 x
  135,2 mm de DJI. Las diferencias son 1,5, 0,8 y 0,2 mm.
- Prueba de navegador: 217 nodos, 53 piezas interiores, 92 objetivos de
  transparencia y cero errores de página. Probado con Chrome sobre una NVIDIA RTX
  5060 Ti.
- El visor funciona sin conexión desde `file://` y no tiene servidor.

Enlaces: [README del ejemplo](examples/mavic-4-pro/README.es.md) ·
[visor sin conexión (inglés)](examples/mavic-4-pro/viewer/mavic4-visor.html) ·
[visor inglés en vivo](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html) ·
[visor en español](examples/mavic-4-pro/viewer/es/mavic4-visor.html) ·
[visor español en vivo](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/es/mavic4-visor.html) ·
[QA](examples/mavic-4-pro/qa/README.md) ·
[fuentes](examples/mavic-4-pro/sources/SOURCES.es.md) ·
[archivo de Blender](examples/mavic-4-pro/blender/mavic4-pro.blend) ·
[GLB](examples/mavic-4-pro/export/mavic4-pro.glb).

## Probado y no probado

Probado en esta versión:

- Instalador y bootstrap de Windows con Windows PowerShell 5.1, incluida una
  instalación completa con `-Spanish`. El bootstrap de dependencias también se
  ejecutó con PowerShell 7.
- Blender 5.2.3 LTS, complemento MCP for Blender y arranque automático del
  puente.
- Python 3.14.2, Node.js 24.13.0, pnpm 10.33.0, uv 0.12.24.
- Instalación e importación de GPT-Researcher.
- Skills en inglés y en español instaladas y listadas por el catálogo de DSH.
- Reimportación del GLB con `VALIDATION_OK`.
- Visores en inglés y en español construidos y probados sin errores de página.
- Capturas del visor, el vídeo de 12,4 s y su versión en español.
- Sitio de GitHub Pages construido, con el visor inglés como raíz del sitio y
  el visor español debajo.

No probado o no hecho:

- Los scripts de shell de macOS/Linux se revisaron sintácticamente con Git Bash,
  pero no se ejecutaron en esta versión. Es posible que falte instalar algún
  paquete del sistema en algunas distribuciones.
- La generación completa se probó con el Mavic 4 Pro. En esta versión no se ha
  generado un segundo objeto como un iPhone 18. Las reglas para objetos no
  publicados están escritas y se aplican en el prompt de la skill.
- No hay plegado de brazos en Blender, fotogrametría, texturas escaneadas ni un
  interior apto para reparación.
- El visor no se probó en Safari, en un teléfono físico ni sin GPU.
- El vídeo no tiene locución. Tiene una pista de audio silenciosa.

Si algo falla, el [tutorial](docs/es/tutorial.md) contiene las comprobaciones y
la recuperación.

## Detalles de la instalación

El bootstrap escribe:

- `~/.model-anything-3d/config.json`
- `~/.model-anything-3d/.env.example`
- `~/.model-anything-3d/research/.venv/` (GPT-Researcher)

Instala Blender y MCP for Blender por sus vías oficiales. El puente establece
`DISABLE_TELEMETRY=true` al arrancar Blender con el complemento. El visor no hace
peticiones de red.

El instalador de arriba copia solo la skill. No modifica las skills existentes.
Si ya existe una carpeta `model-anything-3d`, reemplaza esa carpeta. La skill en
español se copia solo si pasas el interruptor de español.

## Estructura del repositorio

```
skill/model-anything-3d/          skill en inglés, scripts, plantilla de visor
skill/es/modelar-cualquier-cosa-3d/   skill en español
examples/mavic-4-pro/             ejemplo resuelto, renders, visor, QA
media/                            vídeo, GIF, comparativa
docs/                             tutorial (inglés y español)
licenses/                         textos de licencias de terceros
install.ps1, install.sh           instaladores de arriba
index.html, .nojekyll             portada de GitHub Pages
README.es.md                      este README
```

## Licencia

Nuestro código y documentación están bajo la [Licencia MIT](LICENSE). Nuestros
modelos 3D, renders y medios originales están bajo [CC BY 4.0](LICENSE-MEDIA.md),
con los créditos en [CREDITS.md](CREDITS.md). La fotografía de referencia
incluida también es CC BY 4.0 y está atribuida. Blender, MCP for Blender y los
proyectos de investigación profunda son herramientas de terceros con sus propias
licencias y este repositorio no las relicencia. No se conceden derechos de marca.
Mira [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Inglés y español

La versión por defecto es el inglés. La versión española está aparte:

- [README.es.md](README.es.md)
- [docs/es/tutorial.md](docs/es/tutorial.md)
- [skill/es/modelar-cualquier-cosa-3d/SKILL.md](skill/es/modelar-cualquier-cosa-3d/SKILL.md)
- [Ejemplo Mavic en español](examples/mavic-4-pro/README.es.md)
- [Vídeo de demostración en español](media/mavic4-demo.es.mp4)
- [Visor del Mavic en español](examples/mavic-4-pro/viewer/es/mavic4-visor.html)

## Créditos

Los tres proyectos de investigación profunda anteriores, Blender, MCP for
Blender, los equipos de Three.js, esbuild y Playwright, y los fotógrafos y
expedientes públicos que hicieron posible la investigación del Mavic. Mira
[CREDITS.md](CREDITS.md).

Creado por [instak1ll](https://github.com/instak1ll). Se agradecen los comentarios
y las correcciones.
