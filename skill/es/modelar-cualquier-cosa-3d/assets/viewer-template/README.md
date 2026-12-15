# Plantilla de visor

Este es el punto de partida para la carpeta `viewer/` de un proyecto. Usa el
mismo patrón que el ejemplo del Mavic 4 Pro: Three.js, un único HTML sin conexión,
el GLB incrustado en base64 y un script de construcción.

1. Copia esta plantilla en `<proyecto>/viewer/`.
2. Cambia `tools/build.mjs` para que lea `<proyecto>/export/<slug>.glb`.
3. Sustituye las etiquetas del Mavic en `src/index.template.html` y los nombres
   de rigs, vistas y controles de `src/main.js` por los del objeto nuevo.
4. Instala dependencias con `pnpm install` y construye con `pnpm run build`.
5. Prueba con Chrome o Chromium real. Si falta el navegador de Playwright,
   ejecuta `pnpm dlx playwright install chromium`.

La plantilla mantiene a propósito los nombres del Mavic. Son marcadores:
`Prop_FL`, `Gimbal_Yaw_Axis`, `INT_*` y los demás rigs hay que reemplazarlos por
los nombres reales del `.blend` y del GLB.

No confirmes `node_modules`, el bundle intermedio `dist/` ni las capturas de
prueba salvo que el proyecto los necesite. Conserva el HTML generado y el GLB.

Licencias: la plantilla usa Three.js (MIT), esbuild (MIT) y Playwright
(Apache-2.0). En la carpeta `licenses/` del repositorio están los avisos.
