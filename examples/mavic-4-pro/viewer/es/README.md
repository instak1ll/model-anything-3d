# Visor del DJI Mavic 4 Pro

Abre `mavic4-visor.html`. Es un único HTML autocontenido. El GLB del dron va
incrustado en base64 y Three.js 0.186.1 está empaquetado con esbuild. No necesita
servidor ni conexión a internet.

La versión inglesa está en `../mavic4-visor.html`. Su documentación está en
`../README.md`.

## Controles

- Arrastra para orbitar, rueda para acercar y botón derecho o dos dedos para
  desplazar.
- Vistas: 3/4, Frente, Lado, Atrás, Arriba y Abajo. La transición es suave.
- Rayos X: vuelve translúcidos casco, tapas, cámara y motores y enseña la
  colección interior. El interior es una reconstrucción simplificada a partir de
  fotos de la FCC y del desmontaje de EE Times, no un CAD oficial.
- Despiece: separa la tapa, las hélices, la batería, el gimbal y la placa
  inferior. El encuadre se amplía un poco para que no se corte el conjunto.
- Hélices: control de velocidad visual. Giran en sentidos alternos.
- Gimbal: yaw de -22 a 22 grados, pitch de -90 a 70 y roll de -40 a 400. Son los
  rangos controlables de la ficha oficial. Los sliders mueven los ejes
  `Gimbal_Yaw_Axis`, `Gimbal_Pitch_Axis` y `Gimbal_Roll_Axis` del GLB.
- Giro automático: turntable de la cámara.
- Reiniciar vista y controles: vuelve a 3/4 con todo a cero.

## Prueba y reconstrucción

```powershell
cd examples/mavic-4-pro/viewer/es
pnpm install
pnpm run build
pnpm test
```

Al construir, el script lee `../../export/mavic4-pro.glb`, empaqueta `src/main.js`
con esbuild y escribe `mavic4-visor.html`. La prueba escribe su informe en
`capturas/visor-test.json` y capturas de los estados clave.

## Ficheros

- `src/main.js`: escena, cámaras, luces, interacciones y rayos X.
- `src/style.css`: panel, tipografía y adaptación a móvil.
- `src/index.template.html`: estructura HTML.
- `tools/build.mjs`: empaqueta Three.js, el GLB y el CSS en un solo HTML.
- `tools/test_visor.mjs`: prueba visual y funcional.
- `tools/debug_visor.mjs`: diagnóstico de carga.
- `capturas/visor-test.json`: informe de la prueba, cuando se ejecuta.

## Límites

- El visor no es un escaneo. La forma exterior es una reconstrucción 3D fiel en
  piezas y proporciones, estilizada en algunas superficies.
- El interior no es oficial. Las posiciones de la batería, la placa, el
  ventilador y las bobinas son aproximadas.
- El giro de hélices es visual. No hay física de vuelo ni cálculo de
  sustentación.
- El roll de 400 grados puede hacer que la cámara se cruce visualmente con los
  soportes. Es una demostración del rango mecánico, no una simulación de
  colisiones.
- Las marcas DJI y HASSELBLAD están en el modelo como referencia del objeto real.
  Este proyecto es un estudio personal y no está afiliado a DJI.
