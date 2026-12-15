# Renders finales: 3/4 con sombra suave (shadow catcher) y 5 vistas tecnicas con fondo transparente.
# Se ejecuta en headless: blender.exe -b mavic4-pro.blend --python tools\render_final.py
import bpy, os

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(BASE, "renders")
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
floor = bpy.data.objects.get("Studio_Floor")
bottom = bpy.data.objects.get("Studio_Bottom")
cam_3q = bpy.data.objects.get("Cam_3Q")
cam_top = bpy.data.objects.get("Cam_Top")
cam_front = bpy.data.objects.get("Cam_Front")
cam_side = bpy.data.objects.get("Cam_Side")
cam_rear = bpy.data.objects.get("Cam_Rear")
cam_bottom = bpy.data.objects.get("Cam_Bottom")
if not all([floor, bottom, cam_3q, cam_top, cam_front, cam_side, cam_rear, cam_bottom]):
    raise RuntimeError("Falta algun objeto de estudio o camara")

# El interior no se ve en los renders exteriores.
interior = bpy.data.collections.get("M4_INTERIOR")
if interior is not None:
    interior.hide_render = True

scene.camera = cam_3q
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
try:
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
except Exception:
    pass
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '8'
scene.render.resolution_x = 1400
scene.render.resolution_y = 1050
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.view_settings.exposure = 0.0
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

# Encuadre un poco mas abierto para que la helice izquierda no toque el borde.
cam_3q.data.lens = 42.0

floor.hide_render = False
floor.is_shadow_catcher = True
bottom.hide_render = True

def render(cam, name, floor_visible, bottom_visible):
    scene.camera = cam
    floor.hide_render = not floor_visible
    bottom.hide_render = not bottom_visible
    scene.render.filepath = os.path.join(OUT, name)
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print("RENDER_FINAL", name)

render(cam_3q, "final_3q.png", True, False)
render(cam_top, "final_top.png", False, False)
render(cam_front, "final_front.png", False, False)
render(cam_side, "final_side.png", False, False)
render(cam_rear, "final_rear.png", False, False)
render(cam_bottom, "final_bottom.png", False, True)
print("FINAL_RENDERS_DONE")
