# Re-imports the GLB into an empty Blender scene and reports the key checks.
import bpy, os, sys
from mathutils import Vector

GLB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "export", "mavic4-pro.glb"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
objs = list(bpy.context.scene.objects)
meshes = [o for o in objs if o.type == 'MESH']
empties = [o for o in objs if o.type == 'EMPTY']
print("GLB", GLB, os.path.getsize(GLB), "bytes")
print("OBJECTS", len(objs), "MESHES", len(meshes), "EMPTIES", len(empties))
lo = [1e9, 1e9, 1e9]
hi = [-1e9, -1e9, -1e9]
tris = 0
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            lo[i] = min(lo[i], w[i])
            hi[i] = max(hi[i], w[i])
    try:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
    except Exception:
        pass
print("BOUNDS", [round(hi[i] - lo[i], 4) for i in range(3)], "center", [round((hi[i] + lo[i]) / 2, 4) for i in range(3)])
print("TRIS", tris)
print("MATERIALS", sorted({m.name for o in meshes for m in o.data.materials if m}))
print("MATERIAL_COUNT", len({m.name for o in meshes for m in o.data.materials if m}))
names = {o.name for o in objs}
required = ["Body_Hull", "Gimbal_CameraHousing", "Gimbal_Yaw_Axis", "Gimbal_Pitch_Axis", "Gimbal_Roll_Axis", "Prop_FL", "Prop_FR", "Prop_RL", "Prop_RR", "Lens_Hasselblad_Glass", "Logo_Hasselblad", "Logo_DJI", "INT_Battery", "INT_Mainboard", "INT_Fan_Housing", "INT_Camera_PCB", "INT_Motor_FL_Stator", "INT_Gimbal_YawCoil"]
for wanted in required:
    print("HAS", wanted, wanted in names)
print("REQUIRED_MISSING", [name for name in required if name not in names])
print("TOP_LEVEL", [o.name for o in objs if o.parent is None][:30])
print("VALIDATION_OK" if all(name in names for name in required) else "VALIDATION_FAILED")
