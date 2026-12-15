# DJI Mavic 4 Pro deep research

Date: 2026-12-15
Goal: gather real photographs of every side, official dimensions and technical
documentation before building the Blender model.

## Reference photograph included in this repository

- "DJI Mavic 4 Pro Drone in Flight Napeague New York" by Hayden Soloviev,
  CC BY 4.0, via Wikimedia Commons:
  https://commons.wikimedia.org/wiki/File:DJI_Mavic_4_Pro_Drone_in_Flight_Napeague_New_York.jpg
  Local copy: `reference-photo-hayden.jpg`. Attribution and license:
  `licenses/CC-BY-4.0-reference-photo.txt`.

## Main sources (18)

1. **DJI Mavic 4 Pro product page** — https://www.dji.com/mavic-4-pro — product renders and videos.
2. **DJI Store, Mavic 4 Pro** — https://store.dji.com/product/dji-mavic-4-pro — carousel with the drone from several angles and close-ups of the triple-camera gimbal.
3. **DJI Media Center, Mavic 4 Pro announcement** — https://www.dji.com/media-center/announcements/dji-release-mavic-4-pro — official camera and gimbal data.
4. **DJI Mavic 4 Pro User Manual v1.0 EN (PDF)** — https://dl.djicdn.com/downloads/mavic-4-pro/20250513/DJI_Mavic_4_Pro_User_Manual_v1.0_en.pdf — 95 pages. Part diagrams on page 15, camera, gimbal and battery requirements.
5. **DJI Mavic 4 Pro User Manual v1.0 HR (PDF)** — https://dl.djicdn.com/downloads/mavic-4-pro/20250513/DJI_Mavic_4_Pro_User_Manual_v1.0_hr.pdf — battery table: 62 x 44 x 128 mm, about 331 g.
6. **DJI Store, Mavic 4 Pro propellers** — https://store.dji.com/product/dji-mavic-4-pro-propellers — diameter x pitch: 10.5 in x 5.8 in (26.7 x 14.7 cm), 11.8 g each.
7. Prizma Drones specification sheet provided by the project owner — distributor summary of the specifications. It was used for cross-checking; it is not redistributed.
8. **FCC ID SS3-L3AB2410, public filing** — https://fccid.io/SS3-L3AB2410 — external photos (seven views with a ruler), internal photos 1 and 2 (14 views), labels and test setup.
9. **SignalDocket, FCC filing index** — https://signaldocket.com/fcc-id/SS3-L3AB2410/ — readable index of the filing.
10. **FCC OET (official)** — https://apps.fcc.gov/oetcf/eas/reports/ViewExhibitReport.cfm?application_id=wmnx7k2U%2B7%2Br6AOwmpqufQ%3D%3D&fcc_id=SS3-L3AB2410 — blocked by Akamai from our network; the filing was read through fccid.io.
11. **Notebookcheck, leak with a dozen photos** — https://www.notebookcheck.net/DJI-Mavic-4-Pro-Leaker-shares-a-dozen-new-photos-of-Mavic-3-Pro-successor-in-major-new-leak.1005340.0.html — top, bottom and side photos.
12. **Gigazine, Mavic 4 Pro unboxing** — https://gigazine.net/gsc_news/en/20250615-dji-mavic-4-pro-appearance/ — real unit photos: folded, unfolded, transport cover, weight on a scale (1109 g with protection), rear sensors.
13. **Amateur Photographer, review** — https://amateurphotographer.com/review/dji-mavic-4-pro-review/ — drone in flight, lying top view and rear view.
14. **EE Times Japan, teardown** — https://eetimes.itmedia.co.jp/ee/articles/2511/27/news060_2.html — 12 motors inside: 4 flight motors, gimbal motors and camera OIS motors.
15. **DroneZone, Mavic 4 Pro test** — https://www.drone-zone.de/test-dji-mavic-4-pro-der-traum-fuer-drohnen-profis/ — describes the transport cover that clips to the belly and holds the propellers.
16. **DroneXL, specification leak** — https://dronexl.co/2025/04/03/dji-mavic-4-pro-flight-performance-claims-6x-better/ — leaked photos and LiDAR sensor in the right arm.
17. **MakerWorld, "御4pro" 3D model** — https://makerworld.com.cn/zh/models/2725681-yu-4pro-se-cai-ban — MakerLab AI-generated model. Consulted as a visual reference only; not used because it has no authoritative dimensions.
18. **Creator's teardown video** — https://www.youtube.com/watch?v=D5i6fDwDFIk — pending frame-by-frame review for the interior. The exterior does not depend on it.

## Verified official data

- Takeoff weight: 1063 g. Manual MTOM for C2 class: 1085 g.
- Folded with propellers: 257.6 x 124.8 x 106.6 mm.
- Folded without propellers: 257.6 x 124.8 x 103.4 mm.
- Unfolded without propellers: 328.7 x 390.5 x 135.2 mm (length x width x height).
- Propellers: diameter 267 mm, pitch 147 mm, 11.8 g each. Two blades, orange tips.
- Battery: Li-ion 4S, 6654 mAh, 14.32 V nominal, 17.2 V max, 95.3 Wh, about 332 g, 62 x 44 x 128 mm.
- Endurance: 51 minutes maximum, 45 minutes hovering. Maximum speed 25 m/s.
- Cameras: Hasselblad 4/3 CMOS 100 MP, 28 mm equivalent, 72° FOV, f/2.0-11. Medium telephoto 1/1.3" 48 MP, 70 mm equivalent, 35° FOV, f/2.8. Telephoto 1/1.5" 50 MP, 168 mm equivalent, 15° FOV, f/2.8.
- Mechanical gimbal: pitch -164..160°, roll -90..450°, pan -22..22°. Controllable: pitch -90..70°, roll -40..400°, pan -22..22°. Maximum speed 100°/s.
- Internal storage 64 GB. Creator pack 512 GB. O4+ transmission, 6 antennas.
- Parts in the manual: front LiDAR, omnidirectional vision, triple-camera gimbal, auxiliary light, 3D infrared system, battery latches, front LEDs, legs with integrated antennas, status indicators, motors, propellers, intelligent battery, power button, battery LEDs, USB-C and microSD slot.

## Design values (NOT official, derived from photographs)

- The positions of the four motor centers, hull sections, leg heights, arm sizes
  and internal details are derived by measuring the FCC photos, the DJI Store
  renders and the manual. They are marked as design values in the project.
- The interior layout (main board, heat sink and fan, 12 motors) comes from the
  FCC internal photos and the EE Times teardown.

## Rights

The DJI, FCC, Notebookcheck, Gigazine and Amateur Photographer files were used
as local modeling references. They are not redistributed. The included Hayden
Soloviev photograph is CC BY 4.0 and is attributed in the README and in
`licenses/CC-BY-4.0-reference-photo.txt`. The renders and the 3D model are
original work.
