# Exporta el dron (coleccion M4_DRONE y subcolecciones) a un GLB para Three.js y validacion.
import bpy, os, time

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(BASE, "export")
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, "mavic4-pro.glb")

drone = bpy.data.collections.get("M4_DRONE")
if drone is None:
    raise RuntimeError("No existe la coleccion M4_DRONE")
interior = bpy.data.collections.get("M4_INTERIOR")
prev_hide = interior.hide_render if interior is not None else False

if bpy.context.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
objs = list(drone.all_objects)
for o in objs:
    try:
        o.select_set(True)
    except Exception:
        pass
meshes = [o for o in objs if o.type == 'MESH']
if not meshes:
    raise RuntimeError("La coleccion M4_DRONE no tiene mallas")
bpy.context.view_layer.objects.active = meshes[0]
bpy.context.view_layer.update()

# Exportar solo la seleccion del dron. Las luces, suelo y camaras de estudio quedan fuera.
# El interior esta oculto para los renders exteriores; lo destapamos solo durante la exportacion.
if interior is not None:
    interior.hide_render = False
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(
    filepath=OUT,
    export_format='GLB',
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_cameras=False,
    export_lights=False,
    export_extras=False,
)
if interior is not None:
    interior.hide_render = prev_hide
print("EXPORTED", OUT, os.path.getsize(OUT), "bytes", "objects", len(objs), "meshes", len(meshes))
print("MATERIALS", len({m.name for o in meshes for m in o.data.materials if m}))
