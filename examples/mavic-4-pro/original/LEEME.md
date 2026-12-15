# DJI Mavic 4 Pro · modelo Blender, visor 3D y skill

**Fecha:** 2026-12-15
**Sunset:** 2027-03-15
**Estado:** entregable funcional. Revision interna de A13 pasada. Confirmacion visual del Creador pendiente.

## Abrir

- Visor interactivo: `D:\Agentes\proyectos\mavic4-blender\visor\mavic4-visor.html`
- Copia del visor en el proyecto del simulador: `D:\Agentes\proyectos\dron-teardown\mavic4-simulador.html`
- Modelo Blender: `D:\Agentes\proyectos\mavic4-blender\blender\mavic4-pro.blend`
- GLB: `D:\Agentes\proyectos\mavic4-blender\export\mavic4-pro.glb`
- Skill instalada: `C:\Users\Linux\.dsh\skills\modelar-3d-desde-referencias\SKILL.md`

El visor es un solo HTML, sin red y sin servidor. Se abre con doble clic en Chrome.
Arrastra para orbitar, rueda para acercar, boton derecho para desplazar. El panel tiene
las seis vistas, rayos X, despiece, velocidad de helices, yaw/pitch/roll del gimbal y
turntable. El interior se ve con rayos X. El despiece separa tapa, helices, bateria,
gimbal y placa inferior.

## Que se ha hecho

- Deep search de 18 fuentes, con expediente FCC SS3-L3AB2410 (7 fotos externas y 14
  internas), manual v1.0, fichas de DJI, tienda, teardown de EE Times y prensa. El
  detalle esta en `fuentes\FUENTES.md`.
- Modelo programado en Blender 5.2.3 LTS por MCP, en escala de metros, con casco,
  visera, mejillas, tapa, sensores, cuatro brazos con bisagra, patas, motores, helices
  de 267 mm, gimbal de tres camaras y pared de bahia. El gimbal tiene rig de yaw, pitch
  y roll. Las helices tienen empties propios.
- Interior simplificado para rayos X: bateria 4S de 62 x 44 x 128 mm, placa principal
  con blindajes y chips, ventilador, disipador, cuatro estatores de motor, bobinas del
  gimbal, sensores de las tres camaras y bobinas OIS de enfoque. Esta reconstruido a
  partir de las fotos internas FCC y del teardown. No es CAD oficial.
- Seis renders finales en blanco, a 1400 x 1050, con Cycles y 64 muestras. El 3/4 lleva
  sombra real de suelo con shadow catcher suavizada en composicion. Las cinco vistas
  tecnicas son recortes transparentes compuestos sobre blanco.
- Visor Three.js con GLB incrustado y prueba automatizada en Chrome real.
- Skill reutilizable instalada en el catalogo de DSH.

## Entregables

| Que | Donde |
|---|---|
| Visor | `D:\Agentes\proyectos\mavic4-blender\visor\mavic4-visor.html` |
| Hero 3/4 sobre blanco | `D:\Agentes\proyectos\mavic4-blender\renders\final_3q_white.png` |
| Seis vistas | `D:\Agentes\proyectos\mavic4-blender\renders\final_top_white.png`, `final_front_white.png`, `final_side_white.png`, `final_rear_white.png`, `final_bottom_white.png` |
| Comparativa contra referencias | `D:\Agentes\proyectos\mavic4-blender\comparativas\final-vs-refs.jpg` |
| Hoja de las seis vistas | `D:\Agentes\proyectos\mavic4-blender\comparativas\final-six-views.jpg` |
| Blender | `D:\Agentes\proyectos\mavic4-blender\blender\mavic4-pro.blend` |
| GLB | `D:\Agentes\proyectos\mavic4-blender\export\mavic4-pro.glb` |
| Script de construccion | `D:\Agentes\proyectos\mavic4-blender\blender\build_v0.py` |
| Script de renders finales | `D:\Agentes\proyectos\mavic4-blender\tools\render_final.py` |
| Fuentes | `D:\Agentes\proyectos\mavic4-blender\fuentes\FUENTES.md` |
| Prueba del visor | `D:\Agentes\proyectos\mavic4-blender\qa\visor-test.json` |
| Validacion del GLB | `D:\Agentes\proyectos\mavic4-blender\qa\glb-validacion.txt` |
| Medidas propias | `D:\Agentes\proyectos\mavic4-blender\qa\medidas.txt` |
| Revision A13 | `D:\Agentes\proyectos\mavic4-blender\qa\informe.md` |
| Revision A10 | `D:\Agentes\proyectos\mavic4-blender\08_seguridad.md` |
| Skill instalada | `C:\Users\Linux\.dsh\skills\modelar-3d-desde-referencias\SKILL.md` |
| Copia de la skill | `D:\Agentes\proyectos\mavic4-blender\skill\modelar-3d-desde-referencias\SKILL.md` |
| Simulador nuevo | `D:\Agentes\proyectos\dron-teardown\mavic4-simulador.html` |

## Cotas y prueba

La ficha oficial de DJI da 328,7 x 390,5 x 135,2 mm para el dron desplegado sin helices.
El modelo mide 329,5 mm de largo, 392,0 mm de ancho y 135,4 mm de alto sin helices. Las
diferencias son de 0,8 mm, 1,5 mm y 0,2 mm. Con helices el sobre es 527,5 x 604,6 x
143,7 mm. El detalle de la medida esta en `qa\medidas.txt`.

El GLB se reimporto en Blender: 216 objetos, 209 mallas, 7 empties, 73.580 triangulos y
25 materiales. Validacion `VALIDATION_OK`. Rigs y coleccion interior presentes.

La prueba del visor cargo 217 nodos, 209 mallas, 73.580 triangulos, 25 materiales, 53
piezas de interior y 5 grupos de despiece. Cero errores de pagina. GPU ANGLE sobre RTX
5060 Ti. Se probaron las seis vistas, rayos X, despiece al 100 %, gimbal, helices y
turntable. El informe esta en `qa\visor-test.json`.

El portero mecanico paso el HTML, el GLB, el render 3/4 y la comparativa. Los informes
firmados con sha256 estan en `qa\portero-*.md`.

## Reproducir

```powershell
# Reconstruir el modelo en la GUI de Blender con el addon blender_mcp_live
python D:\Agentes\proyectos\mavic4-blender\tools\blender_client.py file D:\Agentes\proyectos\mavic4-blender\blender\build_v0.py

# Exportar y validar el GLB
python D:\Agentes\proyectos\mavic4-blender\tools\blender_client.py file D:\Agentes\proyectos\mavic4-blender\tools\export_glb.py
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b D:\Agentes\proyectos\mavic4-blender\blender\mavic4-pro.blend --python D:\Agentes\proyectos\mavic4-blender\tools\validate_glb.py

# Renders finales
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b D:\Agentes\proyectos\mavic4-blender\blender\mavic4-pro.blend --python D:\Agentes\proyectos\mavic4-blender\tools\render_final.py

# Visor
Set-Location D:\Agentes\proyectos\mavic4-blender\visor
pnpm install --ignore-scripts
pnpm run build
pnpm test
```

## Que NO esta hecho

- No es un escaneo fotogrametrico ni tiene texturas del dron real.
- La superficie del casco es mas suave que la referencia y el gimbal es mas de bloque.
- El interior es aproximado y no sirve como guia de reparacion.
- No hay plegado articulado de brazos. Las cotas oficiales validadas son las de desplegado.
- El simulador anterior, con gas, fisica, seccion y tour, se conserva como archivo
  historico en `D:\Agentes\proyectos\dron-teardown\mavic4-desmontaje.html`. El nuevo
  visor no porta esas funciones.
- El roll extremo puede solapar visualmente con los soportes. No hay colisiones.
- No se ha probado en Safari, en movil real ni en un equipo sin GPU.
- Falta la confirmacion visual del Creador. La revision interna A13 esta hecha.

## Licencia y marca

Estudio personal de reconstruccion a partir de documentacion publica. Sin afiliacion con
DJI. Los logos DJI y HASSELBLAD estan en el modelo como referencia, conviene retirarlos
antes de una distribucion comercial. Las imagenes de `referencias\` tienen derechos de
sus autores y no se declaran libres. Mas detalle en `08_seguridad.md`.
