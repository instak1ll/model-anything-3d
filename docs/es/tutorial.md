# Usar model-anything-3d

Este tutorial va desde un clon nuevo hasta un modelo 3D entregado, y después
enseña a inspeccionarlo y mejorarlo. El [README en español](../../README.es.md)
tiene la visión general y los créditos.

![Visor con rayos X activados](../../examples/mavic-4-pro/viewer/capturas/visor-07-xray.png)

## 1. Instalar

Necesitas Windows 10/11 o macOS/Linux, Git, acceso a internet y permiso para
instalar software.

### Windows

```powershell
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
powershell -ExecutionPolicy Bypass -File install.ps1
```

El instalador copia la skill en inglés en las carpetas que encuentra y ejecuta el
bootstrap de dependencias. Añade `-Spanish` para instalar las dos skills.

Si PowerShell bloquea el script, usa la forma de lanzamiento de arriba en lugar
de cambiar la política de ejecución de toda la máquina. El bootstrap instala
Python, uv, Blender, Node.js, pnpm, MCP for Blender y GPT-Researcher si faltan.
Windows puede pedir permiso mediante UAC o App Installer.

### macOS y Linux

```bash
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
chmod +x install.sh
./install.sh
```

Añade `--spanish` para instalar las dos skills. Los scripts de shell se revisaron
sintácticamente pero no se ejecutaron en esta versión. Si falta un gestor de
paquetes, instala la herramienta que falte desde su sitio oficial y repite el
bootstrap.

### Terminar la instalación

Reinicia la aplicación de tu agente. La skill nueva debe aparecer como
`model-anything-3d`. En DSH, por ejemplo, pruébala con:

> Quiero un iPhone 18.

Si la aplicación necesita un paso manual, copia `skill/model-anything-3d/` en su
carpeta de skills y ejecuta `scripts/bootstrap.ps1` o `scripts/bootstrap.sh` desde
la copia instalada.

## 2. Comprobar las herramientas

Desde la carpeta de la skill, o su copia instalada:

```powershell
python scripts\blender_bridge.py ping
```

En macOS y Linux usa `python3`. Una instalación correcta imprime una respuesta JSON
pequeña. El puente arranca Blender con el complemento MCP si no hay una instancia
viva. El primer arranque puede tardar varios segundos.

No arranques Blender con `blender -b` cuando esperas que MCP funcione. El socket
solo existe en la interfaz viva de Blender. Si hay una ventana vieja de Blender
ocupando el puerto 9876, ciérrala y repite el puente.

El entorno de investigación profunda está en
`~/.model-anything-3d/research/.venv`. Compruébalo con:

```powershell
& "$HOME\.model-anything-3d\research\.venv\Scripts\python.exe" -c "import gpt_researcher; print('ok')"
```

En macOS/Linux usa el `.venv/bin/python` correspondiente. Las claves de API son
opcionales para el flujo normal de búsqueda del host. Para añadirlas, copia
`~/.model-anything-3d/.env.example` a `~/.model-anything-3d/.env` y rellena el
proveedor que uses.

## 3. Hacer la primera petición

Escribe el objeto como se lo dirías a una persona:

- "Quiero un iPhone 18."
- "Modela mi cafetera en 3D con estas fotos."
- "Recrea este mando de consola en 3D, por fuera y por dentro."
- "Modela el salpicadero de un Ford Mustang de 1967, solo el salpicadero."

La skill hace una sola pregunta corta solo si la respuesta cambia el entregable:
qué variante, si quieres el interior o si un concepto es aceptable. Si pides un
objeto no publicado, la investigación puede encontrar solo filtraciones y
patentes. La skill debe etiquetar el resultado como especulativo y no debe
inventar números oficiales.

Para un objeto no publicado, respuestas útiles son:

- "Nivel concepto está bien. Usa las últimas filtraciones creíbles y marca lo
  incierto."
- "Usa mejor la última generación publicada."
- "Aquí tienes cinco fotos de referencia que sí considero fiables."

## 4. Qué hará la skill

1. Crear `proyectos/<slug>/` bajo el workspace.
2. Investigar especificaciones oficiales, el manual, fotos de producto,
   expedientes regulatorios y desmontajes. Guardar enlaces y notas en
   `sources/SOURCES.md`.
3. Etiquetar cada dimensión como oficial, derivada de una foto o supuesta.
4. Construir el objeto en Blender mediante MCP. Un único `build.py` limpia la
   escena y la reconstruye.
5. Guardar `blender/<slug>.blend`, exportar `export/<slug>.glb` y reimportar el
   GLB en un proceso limpio de Blender.
6. Renderizar el 3/4 y las cinco vistas técnicas.
7. Añadir un visor Three.js sin conexión cuando el objeto tenga piezas móviles o
   una vista interesante de rayos X o despiece.
8. Escribir `qa/` y devolver una tarjeta de entrega de 30 segundos.

Una tarjeta típica se parece a esto:

> **Pedido:** concepto de iPhone 18, exterior, últimas filtraciones.
> **Producido:** `proyectos/iphone-18/` con `.blend` especulativo, `.glb`, seis
> renders, visor y lista de fuentes.
> **Abrir primero:** `renders/final_3q_white.png` y `viewer/iphone-18.html`.
> **Evidencia:** reimportación del GLB superada. 18 fuentes. Dimensiones del
> módulo de cámara marcadas como supuestas.
> **No hecho:** no hay CAD oficial. La disposición de cámaras es extrapolada. Los
> botones laterales están simplificados.

## 5. Inspeccionar el resultado

Usa la lista de archivos de la tarjeta de entrega. Normalmente:

- `renders/final_3q_white.png`: enséñalo primero.
- `blender/<slug>.blend`: ábrelo en Blender para editar.
- `export/<slug>.glb`: impórtalo en otras herramientas.
- `viewer/<slug>.html`: ábrelo en Chrome o Chromium. Es sin conexión y contiene el
  GLB.
- `qa/`: evidencia de validación y limitaciones conocidas.
- `sources/SOURCES.md`: de dónde salió cada dato.

El ejemplo del Mavic es la implementación de referencia:

- [README del ejemplo](../../examples/mavic-4-pro/README.es.md)
- [Visor sin conexión](../../examples/mavic-4-pro/viewer/mavic4-visor.html)
- [Visor en español](../../examples/mavic-4-pro/viewer/es/mavic4-visor.html)
- [QA](../../examples/mavic-4-pro/qa/README.md)

## 6. Iterar el modelo

El bucle de mejora más rápido es visual:

1. Compara el render 3/4 con una foto real.
2. Arregla primero la silueta y los volúmenes grandes.
3. Después arregla una pieza característica, como una isla de cámaras, una
   bisagra o una rejilla.
4. Añade detalle de superficie y solo después detalle interior.

Peticiones útiles de seguimiento:

- "La isla de cámaras es demasiado grande. Redúcela y repite los renders."
- "Los brazos quedan demasiado abajo. Compara otra vez con la referencia y
  reintenta."
- "Haz el cuerpo gris grafito, no negro puro, y suaviza los brillos."
- "El visor ya basta. No añadas más piezas interiores."

Pide a la skill que repita la validación del GLB después de cualquier cambio de
geometría. Un `.blend` guardado no es una entrega terminada.

## 7. Detalles de la investigación profunda

La skill usa por defecto las herramientas de búsqueda web de tu host. También
puede ejecutar GPT-Researcher, que ya está instalado:

```powershell
python scripts\deep_research.py "especificaciones del DJI Mavic 4 Pro" --out sources\DEEP-RESEARCH.md
```

El envoltorio se reejecuta con el entorno de investigación gestionado. Sin claves
de proveedor imprime un mensaje claro y se detiene, así que no puede fallar en
silencio. Para investigación con API, rellena `~/.model-anything-3d/.env`.

Los tres proyectos de investigación profunda acreditados por esta versión son
[gpt-researcher](https://github.com/assafelovic/gpt-researcher),
[local-deep-researcher](https://github.com/langchain-ai/local-deep-researcher) y
[open_deep_research](https://github.com/langchain-ai/open_deep_research). Este
bootstrap solo instala GPT-Researcher. Los otros dos se acreditan como
implementaciones de referencia. Blender y
[MCP for Blender](https://github.com/ahujasid/mcp-for-blender) son también
herramientas de terceros instaladas desde sus fuentes.

## 8. Solución de problemas

### La skill no aparece después de instalar

- Reinicia la aplicación del agente.
- Comprueba que la carpeta contiene `SKILL.md` y que el nombre de la carpeta
  coincide con el nombre de la skill.
- Algunos hosts guardan las skills en otra carpeta. Copia
  `skill/model-anything-3d/` en esa carpeta a mano.

### El puente no llega a Blender

- Ejecuta `python scripts\blender_bridge.py ping` y lee el error.
- Ejecuta `python scripts\blender_bridge.py start` para arrancar Blender.
- En Blender, abre Preferencias, Complementos y comprueba que "MCP for Blender"
  está activado. Desactívalo y actívalo otra vez si el instalador lo pide.
- Arranca el servidor MCP desde el panel del complemento si no está ya en marcha.
- Asegúrate de que el puerto 9876 está libre. El complemento lo usa.
- No uses `blender -b` para MCP.

### MCP for Blender no se instala

- Repite el bootstrap. Se puede volver a ejecutar y avisa de lo que ya está
  instalado.
- Revisa la salida por si hay un problema de permisos o una ruta de Blender
  incorrecta.
- En Windows, `winget` viene con App Installer. Si falta, instálalo desde
  Microsoft Store, o instala Blender y uv a mano y repite el bootstrap.

### El visor no carga o WebGL falla

- Abre el HTML en un Chrome o Chromium actual.
- Comprueba que el GLB se ha incluido en el HTML. `pnpm run build` debe indicar la
  ruta del GLB y el tamaño del HTML.
- Ejecuta `pnpm test` y lee `capturas/visor-test.json`.
- Si falta Chrome, ejecuta `pnpm dlx playwright install chromium` y reintenta.

### "Quiero un iPhone 18" devuelve un modelo especulativo

Es lo esperado para un objeto no publicado. El informe debe decir qué valores son
oficiales y cuáles son inferidos. Si quieres el último modelo publicado, pídelo
así. Si el resultado es demasiado incierto, da fotos a la skill o una referencia
oficial.

### El bootstrap de macOS o Linux se para

- Asegúrate de que Git, Homebrew (macOS) o el gestor de paquetes de tu sistema
  (Linux) están disponibles.
- Algunas distribuciones traen un Blender antiguo. Instala la compilación oficial
  actual de Blender y repite el bootstrap. El puente usa `BLENDER_EXE` si lo
  defines.
- Abre una terminal nueva después de instalar uv, Node o pnpm para refrescar el
  PATH.

## 9. Lista de control de calidad

Antes de aceptar una entrega, la tarjeta final debe responder:

- ¿Qué valores son oficiales, derivados y supuestos?
- ¿La reimportación del GLB se superó?
- ¿Existen los seis renders?
- ¿El visor abre sin conexión y se probaron sus controles?
- ¿Qué está simplificado, falta o no está verificado?

Para ver el nivel visual del ejemplo del Mavic, mira
[su QA](../../examples/mavic-4-pro/qa/README.md). El Mavic es una reconstrucción
de aficionado, no CAD oficial. La misma regla se aplica a cada objeto nuevo: una
aproximación fiel y honesta, nunca un escaneo inventado.

## 10. Quitar la skill

Borra la carpeta instalada `model-anything-3d` de la carpeta de skills de tu
agente. Si quieres quitar el entorno gestionado, borra
`~/.model-anything-3d`. Blender, Node y Python siguen instalados como software
normal del sistema. Los archivos de proyecto generados son tuyos.

## 11. Licencias y créditos

El código y la documentación del repositorio son MIT. Nuestros modelos, renders y
medios originales son CC BY 4.0. Las herramientas de terceros conservan sus
licencias. La fotografía de referencia incluida es CC BY 4.0 y está atribuida.
Mira [CREDITS.md](../../CREDITS.md) y
[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).
