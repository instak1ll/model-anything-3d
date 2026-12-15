# Measures the drone with and without propellers from the open .blend and compares it with the official dimensions.
import bpy
from mathutils import Vector

drone = bpy.data.collections.get("M4_DRONE")
if drone is None:
    raise RuntimeError("The M4_DRONE collection was not found")

def dims(objs):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    n = 0
    for o in objs:
        if o.type != 'MESH':
            continue
        if o.name.startswith('INT_'):
            continue
        n += 1
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                lo[i] = min(lo[i], w[i])
                hi[i] = max(hi[i], w[i])
    return n, lo, hi

bpy.context.view_layer.update()
objs = list(drone.all_objects)
n_all, lo_all, hi_all = dims(objs)
n_np, lo_np, hi_np = dims([o for o in objs if not o.name.startswith('Prop_')])

def mm(v):
    return [round(x * 1000.0, 1) for x in v]

print("OFFICIAL_UNFOLDED_WITHOUT_PROPS_MM 328.7 x 390.5 x 135.2 (length x width x height)")
print("OURS_WITHOUT_PROPS_MM", mm(hi_np - lo_np), "X,Y,Z", "bounds", mm(lo_np), mm(hi_np), "meshes", n_np)
print("OURS_WITH_PROPS_MM", mm(hi_all - lo_all), "X,Y,Z", "meshes", n_all)
print("NOTE Order: X width, Y length, Z height. The official sheet lists length x width x height = 328.7 x 390.5 x 135.2")
