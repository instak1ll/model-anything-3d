# Deep search del DJI Mavic 4 Pro

Fecha: 2026-12-15
Objetivo: reunir fotos reales de todos los lados, cotas oficiales y documentacion tecnica antes de modelar en Blender.

## Fuentes principales (18)

1. **DJI Mavic 4 Pro, pagina oficial de producto** — https://www.dji.com/es/mavic-4-pro — renders y videos de producto. De aqui salieron `referencias/dji/*` y el video `dji-hero.mp4`.
2. **DJI Store, Mavic 4 Pro** — https://store.dji.com/es/product/dji-mavic-4-pro — carrusel de 7 imagenes con el dron en varios angulos, ademas de close-up del gimbal de 3 camaras (`referencias/store/carousel-03..06.webp`, `anchor-01.jpg`).
3. **DJI Media Center, anuncio del Mavic 4 Pro** — https://www.dji.com/es/media-center/announcements/dji-release-mavic-4-pro — datos oficiales de camaras y gimbal Infinity.
4. **DJI Mavic 4 Pro User Manual v1.0 EN (PDF)** — https://dl.djicdn.com/downloads/mavic-4-pro/20250513/DJI_Mavic_4_Pro_User_Manual_v1.0_en.pdf — 95 paginas. Diagramas de partes en la pagina 15, requisitos de camaras, gimbal y bateria. Copia local: `D:\Agentes\proyectos\mavic4-blender\fuentes\mavic4-user-manual-en.pdf`.
5. **DJI Mavic 4 Pro User Manual v1.0 HR (PDF)** — https://dl.djicdn.com/downloads/mavic-4-pro/20250513/DJI_Mavic_4_Pro_User_Manual_v1.0_hr.pdf — tabla de bateria: 62 x 44 x 128 mm, unos 331 g.
6. **DJI Store, helices del Mavic 4 Pro** — https://store.dji.com/mo/product/dji-mavic-4-pro-propellers?set_region=MO — diametro x paso: 10.5 in x 5.8 in (26.7 x 14.7 cm), peso 11.8 g por helice. La ficha del usuario coincide: Helices 267 x 147 mm.
7. **Ficha tecnica Prizma Drones (PDF del Creador)** — `C:\Users\Linux\Desktop\Ficha-Tecnica-DJI-Mavic-4-Pro-Especificaciones-Prizma-Drones.pdf` — resumen de especificaciones del distribuidor. Copia de texto en `D:\Agentes\proyectos\dron-teardown\fuentes\ficha-prizma.txt`.
8. **FCC ID SS3-L3AB2410, expediente publico** — https://fccid.io/SS3-L3AB2410 — External Photos (7 vistas con regla), Internal Photos 1 y 2 (14 vistas), etiquetas y test setup. Los PDFs se descargaron a `D:\Agentes\proyectos\mavic4-blender\fuentes\fcc-external.pdf`, `fcc-internal-1.pdf` y `fcc-internal-2.pdf`. Las fotos extraidas estan en `referencias/fcc/` y `referencias/fcc-internal/`.
9. **SignalDocket, expediente FCC** — https://signaldocket.com/fcc-id/SS3-L3AB2410/ — indice legible del expediente. Las miniaturas de su CDN devolvieron HTTP 500, las fotos se obtuvieron del PDF original de FCC.
10. **FCC OET (oficial)** — https://apps.fcc.gov/oetcf/eas/reports/ViewExhibitReport.cfm?application_id=wmnx7k2U%2B7%2Br6AOwmpqufQ%3D%3D&fcc_id=SS3-L3AB2410 — bloqueado por Akamai desde esta red. El expediente se leyo a traves de fccid.io.
11. **Notebookcheck, filtracion con una docena de fotos** — https://www.notebookcheck.net/DJI-Mavic-4-Pro-Leaker-shares-a-dozen-new-photos-of-Mavic-3-Pro-successor-in-major-new-leak.1005340.0.html — fotos de arriba, abajo y lados, cajas y accesorios. Copias en `referencias/notebookcheck/`.
12. **Gigazine, unboxing del Mavic 4 Pro** — https://gigazine.net/gsc_news/en/20250615-dji-mavic-4-pro-appearance/ — fotos reales de la unidad: plegado, desplegado, tapa de transporte, peso en bascula (1109 g con proteccion), parte trasera con sensores. Copias en `referencias/gigazine/`.
13. **Amateur Photographer, review** — https://amateurphotographer.com/review/dji-mavic-4-pro-review/ — fotos del dron en vuelo, vistas superiores yacente y trasera. Copias en `referencias/amateur/`.
14. **EE Times Japan, teardown** — https://eetimes.itmedia.co.jp/ee/articles/2511/27/news060_2.html — 12 motores en el interior: 4 de vuelo, los del gimbal y los de OIS de las camaras. Pagina 2 de 3.
15. **DroneZone, test del Mavic 4 Pro** — https://www.drone-zone.de/test-dji-mavic-4-pro-der-traum-fuer-drohnen-profis/ — describe la tapa de transporte que engancha en el vientre y sujeta las helices, sujeta con elastico en el respiradero trasero.
16. **DroneXL, filtracion de especificaciones** — https://dronexl.co/2025/04/03/dji-mavic-4-pro-flight-performance-claims-6x-better/ — fotos filtradas y sensor LiDAR en el brazo derecho.
17. **MakerWorld, modelo 3D "御4pro"** — https://makerworld.com.cn/zh/models/2725681-yu-4pro-se-cai-ban — modelo generado por MakerLab AI. Se consulto como referencia visual, NO se uso para el modelo por no tener cotas reales y ser generacion automatica.
18. **Video de desmontaje del Creador** — https://www.youtube.com/watch?v=D5i6fDwDFIk — pendiente de revisar fotograma a fotograma para los interiores. No bloquea el exterior.

## Datos oficiales verificados

- Peso de despegue: 1063 g. MTOM para clase C2 en el manual: 1085 g.
- Plegado con helices: 257.6 x 124.8 x 106.6 mm.
- Plegado sin helices: 257.6 x 124.8 x 103.4 mm.
- Desplegado sin helices: 328.7 x 390.5 x 135.2 mm (largo x ancho x alto).
- Heliches: diametro 267 mm, paso 147 mm, 11.8 g cada una. 2 palas, punta naranja.
- Bateria: Li-ion 4S, 6654 mAh, 14.32 V nominal, 17.2 V max, 95.3 Wh, unos 332 g, 62 x 44 x 128 mm.
- Autonomia: 51 min maximo, 45 min en hover. Velocidad maxima 25 m/s.
- Camaras: Hasselblad 4/3 CMOS 100 MP, 28 mm eq, FOV 72 grados, f/2.0-11. Media tele 1/1.3" 48 MP, 70 mm eq, FOV 35 grados, f/2.8. Tele 1/1.5" 50 MP, 168 mm eq, FOV 15 grados, f/2.8.
- Gimbal mecanico: pitch -164..160 grados, roll -90..450 grados, pan -22..22 grados. Controlable: pitch -90..70, roll -40..400, pan -22..22. Velocidad maxima 100 grados/s.
- Almacenamiento interno 64 GB. Pack Creator 512 GB. Transmision O4+, 6 antenas.
- Partes segun el manual: LiDAR frontal, Vision Omnidireccional, gimbal con 3 camaras, luz auxiliar, sistema infrarrojo 3D, pestillos de bateria, LEDs frontales, patas con antenas integradas, indicadores de estado, motores, helices, bateria inteligente, boton de encendido, LEDs de bateria, USB-C, ranura microSD.

## Valores de diseno (NO oficiales, derivados de las fotos)

- Posicion de los 4 centros de motor, secciones del casco, altura de patas, tamanos de brazos y detalles internos: derivados midiendo las fotos de FCC, los renders de DJI Store y el manual. Marcados como diseno en el proyecto.
- El reparto interior (placa principal unica, disipador y ventilador, 12 motores) sale de las fotos internas de FCC y del teardown de EE Times. La simulacion de fisica usara los datos oficiales de bateria y empuje, no valores inventados.

## Derechos

Las fotos de DJI, FCC, Notebookcheck, Gigazine y Amateur Photographer se usan solo como referencia local de modelado. No se distribuyen dentro del entregable. Los renders y el modelo 3D son trabajo propio.
