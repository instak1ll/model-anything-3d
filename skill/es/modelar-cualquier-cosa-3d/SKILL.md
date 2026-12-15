---
name: modelar-cualquier-cosa-3d
description: Crea un modelo 3D real de un objeto físico con Blender via MCP a partir de una petición como "quiero un iPhone 18", "modela este objeto en 3D" o "recrea esta máquina en 3D". Instala Blender, Blender MCP y el stack de investigación profunda en el primer uso. Entrega un .blend, un .glb, renders finales, una comparativa, un visor Three.js y una tarjeta de entrega. Sirve para productos físicos publicados o no anunciados.
---

# Modelar cualquier cosa en 3D

Convierte una petición como "quiero un iPhone 18" o "modela esta cafetera en 3D"
en un paquete 3D defendible con referencias reales. El resultado no es una malla
de texto. Es un proyecto de Blender probado, un GLB, renders finales, un visor
cuando aporta y un informe honesto de lo que se sabe y lo que se supone.

## 0. Primer uso: bootstrap

La carpeta de la skill contiene `scripts/`. Desde la carpeta que contiene este
`SKILL.md`:

- Windows: ejecuta `scripts/bootstrap.ps1`.
- macOS/Linux: ejecuta `scripts/bootstrap.sh`.

El bootstrap comprueba e instala:

1. Blender (compilación oficial).
2. MCP for Blender (`ahujasid/mcp-for-blender`) y su complemento de Blender.
3. El stack de investigación profunda, con GPT-Researcher como motor instalado.
   Las herramientas web nativas del host pueden usarse en la fase de
   investigación.
4. Python, uv, Node y pnpm para el puente y el visor Three.js.
5. Un navegador para capturas y pruebas del visor cuando esté disponible. Si
   falta Chrome o Chromium, instala el navegador de Playwright con
   `pnpm dlx playwright install chromium`.

El bootstrap se puede repetir. Imprime lo que encontró, lo que instaló y lo que
sigue necesitando al usuario. Si pide una contraseña de sistema, explica por qué
y deja que la escriba. No ocultes los errores de instalación.

Después comprueba el puente:

```powershell
python scripts/blender_bridge.py ping
```

En macOS y Linux usa `python3` en lugar de `python`. El puente arranca Blender
con el complemento MCP si no hay una instancia abierta. El primer arranque puede
tardar unos segundos. No uses `blender -b` para MCP, porque el socket del
complemento solo existe en la interfaz viva de Blender.

Si el host no tiene herramienta de búsqueda web, usa GPT-Researcher, que ya está
instalado. Las claves de proveedor viven en `~/.model-anything-3d/.env`. El
envoltorio es `scripts/deep_research.py`. Nunca afirmes que una investigación
salió bien si faltan sus fuentes.

## 1. Entender la petición

Extrae del mensaje del usuario:

- Objeto y variante exacta. "iPhone 18" no basta por sí solo: ¿es el modelo base,
  el Pro, un concepto o un render filtrado?
- Alcance: solo exterior, exterior e interior, piezas imprimibles o mecanismo
  completo.
- Directorio de salida. Usa un `proyectos/<slug>/` nuevo bajo el workspace actual
  o el directorio que indique el usuario. No escribas una ruta concreta de tu
  máquina.

Crea:

```
proyectos/<slug>/
  sources/       SOURCES.md, fotos y documentos de referencia
  blender/       build.py, .blend, scripts de render y exportación
  renders/       renders de vista previa y finales
  export/        .glb
  viewer/        visor Three.js opcional
  qa/            validación y notas de revisión
```

Si la petición es ambigua de una forma que cambia el resultado, haz una sola
pregunta corta. Para un objeto futuro o no anunciado, aplica las reglas de
objetos no publicados de la sección 2 en lugar de pedir al usuario que invente
especificaciones.

## 2. Investigación profunda

Haz una pasada real de investigación. El objetivo son de diez a veinte fuentes.
Prefiere fuentes primarias en este orden:

1. Especificaciones oficiales y páginas de soporte.
2. Manual de usuario o documentación técnica oficial.
3. Galería de producto y tienda oficial del fabricante.
4. Registros regulatorios como FCC (fccid.io) o bases de datos regionales
   equivalentes. Suelen contener fotos externas e internas con regla.
5. Desmontajes reputados, documentación de servicio o prensa especializada.
6. Patentes, expedientes o filtraciones creíbles para objetos futuros.

Guarda cada fuente útil en `sources/SOURCES.md` con URL, título, fecha y qué
aportó. Descarga las fotos de referencia en `sources/` una sola vez. Respeta
sus derechos. No distribuyas fotos de referencia con copyright en un
repositorio público salvo que la licencia lo permita de forma explícita.

Construye una tabla de dimensiones en las notas de investigación. Marca cada
valor como:

- `official` (existe fuente),
- `derived-from-photo` (medido a partir de una referencia conocida), o
- `assumed` (necesita confirmación).

Nunca presentes un valor supuesto como número oficial.

Para electrónica, busca el número de modelo y el FCC ID. Para vehículos, juegos,
muebles o electrodomésticos, usa el mismo principio: busca los diagramas
oficiales más cercanos, fotos desde varios ángulos y un desmontaje o servicio
independiente. Guarda copias locales de páginas e imágenes para que el trabajo
no dependa de que un enlace siga vivo.

### Objetos no publicados o futuros

Un objeto como "iPhone 18" puede no tener especificaciones oficiales. No las
inventes. Investiga filtraciones, patentes, renders, avistamientos regulatorios y
reportes creíbles. Marca el modelo como especulativo o conceptual. En la tarjeta
de entrega, di qué partes son oficiales y cuáles son extrapoladas. Si el material
disponible es demasiado escaso para un resultado responsable, pide una foto de
referencia al usuario u ofrece modelar la última generación publicada.

Las herramientas de búsqueda del host son lo normal. Si no están disponibles,
ejecuta GPT-Researcher mediante el envoltorio:

```powershell
python scripts/deep_research.py "especificaciones del objeto" --out sources/DEEP-RESEARCH.md
```

El entorno de investigación del bootstrap está en
`~/.model-anything-3d/research/.venv`. El envoltorio se reejecuta con ese Python.
Las claves de proveedor van en `~/.model-anything-3d/.env`. Copia `.env.example`
a `.env` en esa carpeta.

## 3. Construir en Blender mediante MCP

Usa el puente:

```powershell
# ejecutar un archivo de Python contra la escena viva de Blender
python scripts/blender_bridge.py file blender/build.py

# inspeccionar la escena o ejecutar comprobaciones rápidas
python scripts/blender_bridge.py scene
python scripts/blender_bridge.py code "import bpy; print(len(bpy.data.objects))"
python scripts/blender_bridge.py screenshot renders/check.png 1400
```

El puente habla con el complemento MCP for Blender. No edites el `.blend` a mano
fuera de los scripts. Mantén un único `build.py` que limpie la escena y vuelva a
construirlo todo para que el resultado sea reproducible.

Sistema de coordenadas: X lateral, +Y frente, +Z arriba, metros. Empieza por las
dimensiones reales. Construye en este orden:

1. Silueta y volúmenes principales: casco, morro, brazos, patas, módulo de
   cámara o el equivalente del objeto.
2. Piezas características. Para un teléfono: cuerpo, isla de cámaras, lentes,
   botones, marco, rejillas del altavoz, cristal. Para un dron: brazos, bisagras,
   motores, hélices, gimbal, sensores. Para cualquier objeto: estudia primero las
   fotos.
3. Paneles, uniones, tornillos, rejillas, puertos, etiquetas e inserciones.
4. Componentes internos si el objeto tiene mecanismos visibles y el usuario
   quiere rayos X o despiece. Baterías, placas, ventiladores, motores y bobinas
   deben ser simplificados pero colocados según las fotos reales.
5. Materiales con color base, metalness y rugosidad realistas. Los cuerpos
   oscuros rara vez son negro puro.
6. Rigs: empties en los pivotes reales para las piezas móviles. Nombres estables
   como `Gimbal_Yaw_Axis`, `Prop_FL`, etc. son esenciales para el visor.

Modela por capas de detalle. Renderiza las seis vistas y compáralas con las fotos
después de la silueta, después de las piezas principales y al final. Arregla la
forma grande antes de añadir tornillos pequeños. La hoja de comparación es la
verdad.

Trampas de Blender que debes evitar:

- Llama a `bpy.context.view_layer.update()` antes de leer `matrix_world` después
  de reparentar. Si no, las piezas saltan.
- Reparenta preservando la matriz de mundo. No dejes inversas de padre obsoletas.
- La exposición de Cycles se quema con facilidad. Usa AgX, exposición 0 y luces
  moderadas.
- Un panel envolvente sobre un casco curvo puede sobresalir. Recorta su anchura a
  la del casco en cada Y.
- Oculta la colección interior en los renders exteriores, pero inclúyela en el
  GLB para el modo rayos X.
- Prueba las imágenes renderizadas reales, no solo el grafo de la escena.

## 4. Exportar y validar

1. Guarda `blender/<slug>.blend`.
2. Exporta la colección del objeto a `export/<slug>.glb` con solo sus mallas y
   rigs. Aplica modificadores. Excluye el suelo de estudio, luces y cámaras.
3. Reimporta el GLB en un proceso de Blender limpio y sin interfaz e informa:
   número de objetos, mallas, triángulos, límites, materiales y presencia de cada
   rig.
4. Compara los límites con las dimensiones oficiales y anota la diferencia.

No digas "modelo listo" hasta que pase el script de reimportación. Un GLB que
Blender reimporta pero un navegador no abre no está terminado.

## 5. Renders finales

Renderiza como mínimo:

- un 3/4 de portada,
- vistas de frente, detrás, lado, arriba y abajo.

Usa un estudio blanco. Una receta práctica son renders con transparencia de
película, un suelo shadow catcher y composición sobre blanco. El 3/4 puede
conservar una sombra de contacto suave. Las vistas técnicas quedan más limpias
con el suelo oculto. Cuando el objeto tiene mecanismo, incluye un render de
rayos X o de despiece.

Construye una hoja de comparación contra las fotos de referencia reales.
Mírala. Di las coincidencias y las diferencias más fuertes en el informe de QA.
No ocultes los puntos flojos.

## 6. Visor

Usa la plantilla de Three.js incluida en `assets/viewer-template/` cuando el
objeto tenga piezas móviles, capas o una historia útil de rayos X o despiece. Es
el mismo patrón del ejemplo resuelto: adapta los nombres de nodos, los controles
y el texto, manteniendo la órbita, los rayos X y el despiece. Usa `pnpm` para
cualquier trabajo de Node, nunca `npm` ni `npx`. El visor debe ser un único HTML
sin conexión con el GLB incrustado. Aporta:

- órbita y seis cámaras predefinidas,
- rayos X o corte, con el interior visible,
- despiece y reensamblaje,
- controles de las piezas móviles reales,
- un botón de reinicio y giro automático de cámara,
- una nota visible que diga que el modelo es una reconstrucción y no un CAD
  oficial.

Nombra los nodos a conciencia. El código del visor debe guiarse por esos
nombres. Clona los materiales antes de hacerlos transparentes para que una malla
no vuelva translúcido un material compartido. Usa Chrome o Chromium real para
probar y revisa la consola en busca de errores.

## 7. QA y entrega

Comprueba y escribe en `qa/`:

- fuentes y dimensiones, con etiquetas de procedencia,
- informe de reimportación del GLB,
- informe de prueba del visor con capturas de los estados clave,
- revisión visual final, incluidas las limitaciones.

El mensaje final al usuario es una **tarjeta de 30 segundos**:

- qué pidió,
- qué se produjo,
- qué abrir o mirar primero,
- la evidencia más fuerte (pruebas, dimensiones, renders),
- qué no está hecho, es aproximado o no está verificado.

Si el usuario pidió un objeto no publicado, repite que es especulativo. Si el
resultado se rechaza por motivos visuales, arregla primero la silueta y las
piezas principales, después repite la comparación. No te escondas detrás de una
lista larga de funciones.

## 8. Puerta de calidad

- [ ] Hay fuentes reales para cada dimensión importante o está marcada como
  supuesta.
- [ ] La construcción es reproducible desde un script.
- [ ] Blender se reabre sin errores y el GLB se reimporta.
- [ ] Existen seis renders y se han comparado con las referencias.
- [ ] Los rigs y sus nombres son estables.
- [ ] El visor abre sin conexión y sus controles están probados.
- [ ] Se respetan las licencias de las herramientas instaladas y del material de
  referencia.
- [ ] La tarjeta de entrega dice qué falta.

## 9. Ejemplo resuelto

`examples/mavic-4-pro` es la implementación de referencia: un DJI Mavic 4 Pro
construido con especificaciones públicas, el manual y fotos de FCC. Incluye la
construcción de Blender, un GLB con rigs, renders finales, un visor de navegador
y una carpeta de QA. Úsalo como patrón, no como una lista fija de piezas. Cada
objeto nuevo necesita su propia investigación.
