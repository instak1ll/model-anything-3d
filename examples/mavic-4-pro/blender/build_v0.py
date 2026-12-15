# build_v0.py - DJI Mavic 4 Pro, modelado con cotas oficiales y fotos FCC/DJI.
# Ejecutar desde Blender (GUI) a traves del addon MCP for Blender.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

R = math.radians
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENDER_DIR = os.path.join(BASE, "renders")
BLEND_PATH = os.path.join(BASE, "blender", "mavic4-pro.blend")
os.makedirs(RENDER_DIR, exist_ok=True)

# ----------------------------------------------------------------------------
# Limpieza
# ----------------------------------------------------------------------------
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for col in list(bpy.data.collections):
    bpy.data.collections.remove(col)
for block in list(bpy.data.meshes) + list(bpy.data.curves) + list(bpy.data.materials):
    try:
        block.user_clear()
        if block.users == 0:
            if isinstance(block, bpy.types.Mesh):
                bpy.data.meshes.remove(block)
            elif isinstance(block, bpy.types.Curve):
                bpy.data.curves.remove(block)
            elif isinstance(block, bpy.types.Material):
                bpy.data.materials.remove(block)
    except Exception:
        pass
for f in list(bpy.data.fonts):
    try:
        bpy.data.fonts.remove(f)
    except Exception:
        pass

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'MILLIMETERS'

# ----------------------------------------------------------------------------
# Colecciones
# ----------------------------------------------------------------------------
def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c

DRONE = coll("M4_DRONE")
C_BODY = coll("M4_BODY", DRONE)
C_ARMS = coll("M4_ARMS", DRONE)
C_PROP = coll("M4_PROPULSION", DRONE)
C_GIM = coll("M4_GIMBAL", DRONE)
C_DET = coll("M4_DETAILS", DRONE)
C_RIG = coll("M4_RIG", DRONE)
C_INT = coll("M4_INTERIOR", DRONE)
STUDIO = coll("M4_STUDIO")

# ----------------------------------------------------------------------------
# Materiales
# ----------------------------------------------------------------------------
def PBR(name, base, metallic=0.0, rough=0.45, coat=0.0, coat_rough=0.05,
        emission=None, emit_strength=0.0, alpha=1.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (base[0], base[1], base[2], 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    for key, val in (("Coat Weight", coat), ("Coat Roughness", coat_rough),
                     ("Alpha", alpha), ("Transmission Weight", transmission), ("IOR", ior)):
        sock = b.inputs.get(key)
        if sock is not None:
            sock.default_value = val
    if emission is not None:
        for key in ("Emission Color", "Emission"):
            sock = b.inputs.get(key)
            if sock is not None:
                sock.default_value = (emission[0], emission[1], emission[2], 1.0)
                break
        es = b.inputs.get("Emission Strength")
        if es is not None:
            es.default_value = emit_strength
    m.diffuse_color = (base[0], base[1], base[2], alpha)
    return m

M_BODY = PBR("M4_BodyGraphite", (0.030, 0.032, 0.036), metallic=0.28, rough=0.40)
M_TOPC = PBR("M4_TopCover", (0.038, 0.041, 0.045), metallic=0.25, rough=0.38)
M_ARM = PBR("M4_ArmGrey", (0.085, 0.089, 0.094), metallic=0.35, rough=0.36)
M_GIM = PBR("M4_GimbalBlack", (0.006, 0.006, 0.008), metallic=0.35, rough=0.30, coat=0.3)
M_GIMFACE = PBR("M4_GimbalFace", (0.014, 0.015, 0.017), metallic=0.25, rough=0.34)
M_MOTOR = PBR("M4_MotorBlack", (0.008, 0.008, 0.010), metallic=0.55, rough=0.32)
M_PROP = PBR("M4_PropCharcoal", (0.012, 0.013, 0.015), metallic=0.10, rough=0.36)
M_ORANGE = PBR("M4_Orange", (1.0, 0.19, 0.012), metallic=0.0, rough=0.35)
M_ORANGE_RING = PBR("M4_OrangeRing", (0.70, 0.12, 0.008), metallic=0.10, rough=0.40)
M_RUBBER = PBR("M4_Rubber", (0.007, 0.007, 0.008), metallic=0.0, rough=0.88)
M_METAL = PBR("M4_Metal", (0.30, 0.31, 0.33), metallic=1.0, rough=0.24)
M_DMETAL = PBR("M4_DarkMetal", (0.020, 0.021, 0.023), metallic=0.85, rough=0.30)
M_BOTTOMP = PBR("M4_BottomPlate", (0.055, 0.058, 0.062), metallic=0.60, rough=0.42)
M_GLASS = PBR("M4_LensGlass", (0.002, 0.007, 0.018), metallic=0.0, rough=0.02, coat=1.0, coat_rough=0.01, ior=1.55)
M_GLASSBLUE = PBR("M4_LensBlue", (0.008, 0.015, 0.060), metallic=0.0, rough=0.03, coat=1.0, coat_rough=0.01)
M_TEXT = PBR("M4_TextLight", (0.68, 0.70, 0.73), metallic=0.2, rough=0.45)
M_DARK = PBR("M4_VentBlack", (0.002, 0.002, 0.003), metallic=0.0, rough=0.85)
M_LED_W = PBR("M4_LEDWhite", (0.8, 0.9, 1.0), rough=0.3, emission=(0.6, 0.8, 1.0), emit_strength=2.0)
M_LED_B = PBR("M4_LEDBlue", (0.1, 0.3, 1.0), rough=0.3, emission=(0.1, 0.4, 1.0), emit_strength=2.5)
M_LED_O = PBR("M4_LEDAmber", (1.0, 0.35, 0.03), rough=0.3, emission=(1.0, 0.3, 0.02), emit_strength=2.0)
M_FLOOR = PBR("M4_StudioFloor", (0.22, 0.225, 0.24), metallic=0.0, rough=0.58)

# Materiales interiores (reconstruccion a partir de fotos FCC y teardown EE Times)
M_PCB = PBR("M4_InternalPCB", (0.004, 0.018, 0.010), metallic=0.20, rough=0.52)
M_COPPER = PBR("M4_InternalCopper", (0.55, 0.20, 0.05), metallic=1.0, rough=0.34)
M_SHIELD = PBR("M4_InternalShield", (0.16, 0.17, 0.19), metallic=1.0, rough=0.28)
M_CELL = PBR("M4_InternalBattery", (0.016, 0.022, 0.034), metallic=0.35, rough=0.45)
M_FAN = PBR("M4_InternalFan", (0.010, 0.010, 0.012), metallic=0.10, rough=0.42)
M_INT_WHITE = PBR("M4_InternalLabel", (0.45, 0.47, 0.50), metallic=0.4, rough=0.45)

# ----------------------------------------------------------------------------
# Utilidades de malla
# ----------------------------------------------------------------------------
def sharp_smooth(me, sharp_deg=38.0):
    for p in me.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for e in bm.edges:
        if len(e.link_faces) == 2:
            try:
                a = e.calc_face_angle(0.0)
            except Exception:
                a = 0.0
            if a > R(sharp_deg):
                e.smooth = False
    bm.to_mesh(me)
    bm.free()

def mesh_from_data(name, verts, faces, mats, collection, smooth=True, sharp_deg=38.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(verbose=False)
    me.update()
    for m in mats:
        me.materials.append(m)
    if smooth:
        sharp_smooth(me, sharp_deg)
    else:
        for p in me.polygons:
            p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob

def add_bevel(ob, width=0.0006, segments=2, angle=40.0):
    md = ob.modifiers.new("Bevel", 'BEVEL')
    md.width = width
    md.segments = segments
    md.limit_method = 'ANGLE'
    md.angle_limit = R(angle)
    return md

def loft_rings(name, rings, mats, collection, cap=True, smooth=True, sharp_deg=38.0):
    n = len(rings[0])
    verts = []
    for ring in rings:
        for p in ring:
            verts.append(tuple(p))
    faces = []
    for i in range(len(rings) - 1):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            c = (i + 1) * n + (j + 1) % n
            d = (i + 1) * n + j
            faces.append((a, b, c, d))
    if cap:
        # tapones con abanico desde el centroide
        for idx, ring in ((0, rings[0]), (len(rings) - 1, rings[-1])):
            cen = sum((Vector(p) for p in ring), Vector()) / len(ring)
            ci = len(verts)
            verts.append(tuple(cen))
            base = idx * n
            for j in range(n):
                a = base + j
                b = base + (j + 1) % n
                if idx == 0:
                    faces.append((ci, b, a))
                else:
                    faces.append((ci, a, b))
    return mesh_from_data(name, verts, faces, mats, collection, smooth=smooth, sharp_deg=sharp_deg)

def superellipse_pts(n=32, e=3.6, phase=0.0):
    pts = []
    for i in range(n):
        t = phase + 2.0 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x = math.copysign(abs(c) ** (2.0 / e), c)
        z = math.copysign(abs(s) ** (2.0 / e), s)
        pts.append((x, z))
    return pts

def ring_y(y, cx, hw, zb, zt, e=3.6, n=32):
    zc = 0.5 * (zb + zt)
    hh = 0.5 * (zt - zb)
    out = []
    for (x, z) in superellipse_pts(n, e):
        out.append((cx + hw * x, y, zc + hh * z))
    return out

def ring_z(z, cx, cy, hw, hd, e=3.2, n=32):
    out = []
    for (x, y) in superellipse_pts(n, e):
        out.append((cx + hw * x, cy + hd * y, z))
    return out

def ring_x(x, cy, cz, hd, hh, e=3.2, n=32):
    out = []
    for (y, z) in superellipse_pts(n, e):
        out.append((x, cy + hd * y, cz + hh * z))
    return out

def revolve_z(name, cx, cy, profile, mats, collection, n=40, cap=True, smooth=True, sharp_deg=35.0):
    rings = []
    for (z, r) in profile:
        rings.append(ring_z(z, cx, cy, r, r, e=2.0, n=n))
    return loft_rings(name, rings, mats, collection, cap=cap, smooth=smooth, sharp_deg=sharp_deg)

def cyl_axis(name, axis, c1, c2, r, mats, collection, n=36, cap=True, bevel=0.0, smooth=True, sharp_deg=35.0):
    """Cilindro a lo largo de axis ('X','Y','Z'). c1 y c2 son las coordenadas en ese eje.
    Para X: c1=(Y,Z); para Y: c1=(X,Z); para Z: c1=(X,Y). c2=(coord_inicial, coord_final)."""
    rings = []
    if axis == 'Y':
        cx, cz = c1
        for y in (c2[0], c2[1]):
            rings.append([(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
    elif axis == 'X':
        cy, cz = c1
        for x in (c2[0], c2[1]):
            rings.append([(x, cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
    elif axis == 'Z':
        cx, cy = c1
        for z in (c2[0], c2[1]):
            rings.append([(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)])
    ob = loft_rings(name, rings, mats, collection, cap=cap, smooth=smooth, sharp_deg=sharp_deg)
    if bevel > 0:
        add_bevel(ob, bevel, 2, 45.0)
    return ob

def box(name, center, size, mats, collection, rot_z=0.0, smooth=False, bevel=0.0):
    cx, cy, cz = center
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if rot_z:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'))
    for v in bm.verts:
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    bmesh_sharp = False
    if smooth:
        sharp_smooth(me)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    if bevel > 0:
        add_bevel(ob, bevel, 2, 40.0)
    return ob

def ellipsoid(name, center, radii, mats, collection, rot_z=0.0, segs=24, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co.x *= radii[0]
        v.co.y *= radii[1]
        v.co.z *= radii[2]
    if rot_z:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'))
    for v in bm.verts:
        v.co += Vector(center)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    sharp_smooth(me, 60.0)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob

def torus_y(name, center, major_r, minor_r, mats, collection, n_major=48, n_minor=16):
    cx, cy, cz = center
    verts = []
    for i in range(n_major):
        u = 2 * math.pi * i / n_major
        for j in range(n_minor):
            v = 2 * math.pi * j / n_minor
            rr = major_r + minor_r * math.cos(v)
            x = rr * math.cos(u)
            z = rr * math.sin(u)
            y = minor_r * math.sin(v)
            verts.append((cx + x, cy + y, cz + z))
    faces = []
    for i in range(n_major):
        for j in range(n_minor):
            a = i * n_minor + j
            b = ((i + 1) % n_major) * n_minor + j
            c = ((i + 1) % n_major) * n_minor + (j + 1) % n_minor
            d = i * n_minor + (j + 1) % n_minor
            faces.append((a, b, c, d))
    return mesh_from_data(name, verts, faces, mats, collection, smooth=True, sharp_deg=70.0)

def get_font(path):
    try:
        for f in bpy.data.fonts:
            if f.filepath == path:
                return f
        return bpy.data.fonts.load(path)
    except Exception:
        return None

FONT_BOLD = get_font(r"C:\Windows\Fonts\segoeuib.ttf")
FONT_SEMI = get_font(r"C:\Windows\Fonts\bahnschrift.ttf")

def make_text(name, body, size, font, mat, collection, matrix_world, align='CENTER', extrude=0.00015, spacing=1.0):
    cu = bpy.data.curves.new(name + "_curve", type='FONT')
    cu.body = body
    cu.size = size
    if font:
        cu.font = font
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    cu.space_character = spacing
    cu.fill_mode = 'BOTH'
    ob = bpy.data.objects.new(name + "_tmp", cu)
    collection.objects.link(ob)
    ob.matrix_world = matrix_world
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    deps.update()
    ev = ob.evaluated_get(deps)
    me = bpy.data.meshes.new_from_object(ev)
    me.name = name
    me.materials.append(mat)
    new = bpy.data.objects.new(name, me)
    collection.objects.link(new)
    new.matrix_world = matrix_world
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    return new

def parent_keep_world(child, parent):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw
    bpy.context.view_layer.update()

def empty(name, location, collection, parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.02
    e.location = location
    collection.objects.link(e)
    bpy.context.view_layer.update()
    if parent is not None:
        e.parent = parent
        e.matrix_parent_inverse = parent.matrix_world.inverted()
        e.matrix_world = Matrix.Translation(location)
        bpy.context.view_layer.update()
    return e

# ----------------------------------------------------------------------------
# Perfil del casco
# ----------------------------------------------------------------------------
HULL = [
    (-0.040, 0.030, 0.106, 0.068),
    (-0.036, 0.040, 0.113, 0.064),
    (-0.028, 0.048, 0.119, 0.060),
    (-0.015, 0.054, 0.125, 0.057),
    ( 0.005, 0.057, 0.130, 0.055),
    ( 0.035, 0.059, 0.133, 0.054),
    ( 0.065, 0.059, 0.133, 0.054),
    ( 0.090, 0.058, 0.130, 0.056),
    ( 0.110, 0.056, 0.126, 0.060),
    ( 0.124, 0.052, 0.119, 0.066),
    ( 0.132, 0.047, 0.112, 0.073),
    ( 0.136, 0.043, 0.105, 0.078),
]

def hull_at(y):
    if y <= HULL[0][0]:
        return HULL[0][1:]
    if y >= HULL[-1][0]:
        return HULL[-1][1:]
    for i in range(len(HULL) - 1):
        y0, w0, t0, b0 = HULL[i]
        y1, w1, t1, b1 = HULL[i + 1]
        if y0 <= y <= y1:
            f = (y - y0) / (y1 - y0)
            return (w0 + (w1 - w0) * f, t0 + (t1 - t0) * f, b0 + (b1 - b0) * f)
    return HULL[-1][1:]

def hull_params(y):
    hw, zt, zb = hull_at(y)
    wt = 0.88 * hw                 # meseta plana superior
    zs = zt - 0.35 * (zt - zb)     # hombro achaflanado
    return hw, wt, zt, zb, zs

def hull_top(x, y):
    hw, wt, zt, zb, zs = hull_params(y)
    u = abs(x)
    if u <= wt:
        return zt
    if u < hw:
        return zt - (u - wt) / max(hw - wt, 1e-9) * (zt - zs)
    return zs

def hull_bottom(x, y):
    hw, zt, zb = hull_at(y)
    zc = 0.5 * (zb + zt)
    hh = 0.5 * (zt - zb)
    e = 4.3
    u = min(1.0, abs(x) / max(hw, 1e-6))
    return zc - hh * (1.0 - u ** e) ** (1.0 / e)

def hull_ring(y):
    hw, wt, zt, zb, zs = hull_params(y)
    zc = 0.5 * (zt + zb)
    hh = 0.5 * (zt - zb)
    e = 4.3
    right = []
    nl = 10
    for i in range(nl + 1):
        t = -math.pi / 2 + (math.pi / 2) * i / nl
        c, s = math.cos(t), math.sin(t)
        x = hw * math.copysign(abs(c) ** (2.0 / e), c) if abs(c) > 1e-12 else 0.0
        if abs(s) <= 1e-12:
            z = zc
        else:
            z = zc + hh * math.copysign(abs(s) ** (2.0 / e), s)
        right.append((x, z))
    for i in range(1, 4):
        right.append((hw, zc + (zs - zc) * i / 3.0))
    for i in range(1, 6):
        f = i / 5.0
        right.append((hw + (wt - hw) * f, zs + (zt - zs) * f))
    for i in range(1, 6):
        right.append((wt * (1.0 - i / 5.0), zt))
    pts = right + [(-x, z) for (x, z) in reversed(right[1:-1])]
    return [(x, y, z) for (x, z) in pts]

# ----------------------------------------------------------------------------
# Casco principal
# ----------------------------------------------------------------------------
ys = [HULL[0][0] + (HULL[-1][0] - HULL[0][0]) * i / 30 for i in range(31)]
rings = []
for y in ys:
    rings.append(hull_ring(y))
hull = loft_rings("Body_Hull", rings, [M_BODY], C_BODY, cap=True, smooth=True, sharp_deg=50.0)

# visera del morro, por encima del gimbal (da el perfil de "capucha" del Mavic 4 Pro)
hood_sections = [
    (0.110, 0.055, 0.0800, 0.1300),
    (0.122, 0.052, 0.0840, 0.1255),
    (0.132, 0.045, 0.0900, 0.1180),
    (0.140, 0.036, 0.0950, 0.1100),
    (0.146, 0.031, 0.0980, 0.1045),
]
hood_rings = [ring_y(y, 0.0, hw, zb, zt, e=5.0, n=36) for (y, hw, zb, zt) in hood_sections]
hood = loft_rings("Body_NoseHood", hood_rings, [M_BODY], C_BODY, cap=True, smooth=True, sharp_deg=50.0)

# mejillas laterales del morro, que abrazan el gimbal por los lados
cheek_sections = [
    (0.116, 0.0435, 0.0105, 0.066, 0.106),
    (0.128, 0.0450, 0.0100, 0.064, 0.106),
    (0.140, 0.0440, 0.0090, 0.066, 0.104),
    (0.150, 0.0420, 0.0080, 0.070, 0.100),
    (0.158, 0.0390, 0.0065, 0.074, 0.096),
]
for sx, tag in ((-1, "L"), (1, "R")):
    cheek_rings = []
    for (y, cx, hw, zb, zt) in cheek_sections:
        cheek_rings.append(ring_y(y, sx * cx, hw, zb, zt, e=3.8, n=28))
    loft_rings(f"Body_NoseCheek_{tag}", cheek_rings, [M_BODY], C_BODY, cap=True, smooth=True, sharp_deg=45.0)

# pared negra redondeada al fondo del hueco del gimbal
bay_rings = [
    ring_y(0.1340, 0.0, 0.0340, 0.0280, 0.1000, e=3.5, n=32),
    ring_y(0.1380, 0.0, 0.0340, 0.0280, 0.1000, e=3.5, n=32),
]
bay_back = loft_rings("Gimbal_BayBack", bay_rings, [M_DARK], C_GIM, cap=True, smooth=True, sharp_deg=45.0)

# perfil de la visera para colocar sensores encima
def hood_at(y):
    if y <= hood_sections[0][0]:
        return hood_sections[0][1:]
    if y >= hood_sections[-1][0]:
        return hood_sections[-1][1:]
    for i in range(len(hood_sections) - 1):
        y0, w0, b0, t0 = hood_sections[i]
        y1, w1, b1, t1 = hood_sections[i + 1]
        if y0 <= y <= y1:
            f = (y - y0) / (y1 - y0)
            return (w0 + (w1 - w0) * f, b0 + (b1 - b0) * f, t0 + (t1 - t0) * f)
    return hood_sections[-1][1:]

def hood_top(x, y):
    hw, zb, zt = hood_at(y)
    zc = 0.5 * (zb + zt)
    hh = 0.5 * (zt - zb)
    e = 5.0
    u = min(1.0, abs(x) / max(hw, 1e-6))
    return zc + hh * (1.0 - u ** e) ** (1.0 / e)

# panel superior (tapa) siguiendo la superficie
def add_panel(name, y0, y1, half_w, corner, mat, collection, upward=True, thick=0.0015, offset=0.0008,
              ny=30, nx=14, base_fn=None, taper_rear=1.0, taper_front=1.0, taper_y=0.03,
              max_width_fn=None):
    fn = base_fn or hull_top
    ys = []
    for i in range(ny + 1):
        ys.append(y0 + (y1 - y0) * i / ny)
    def width_at(y):
        rc = min(corner, half_w)
        ylo, yhi = y0 + rc, y1 - rc
        if y < ylo:
            d = ylo - y
            val = (half_w - rc) + math.sqrt(max(0.0, rc * rc - d * d))
        elif y > yhi:
            d = y - yhi
            val = (half_w - rc) + math.sqrt(max(0.0, rc * rc - d * d))
        else:
            val = half_w
        if y < taper_y:
            f = taper_rear + (1.0 - taper_rear) * (y - y0) / max(1e-9, taper_y - y0)
        else:
            f = 1.0 + (taper_front - 1.0) * (y - taper_y) / max(1e-9, y1 - taper_y)
        val = val * f
        if max_width_fn is not None:
            val = min(val, max_width_fn(y))
        return max(0.0, val)
    verts = []
    top_i = len(verts)
    for y in ys:
        w = width_at(y)
        for j in range(nx + 1):
            x = -w + 2 * w * j / nx
            z = fn(x, y) + offset
            verts.append((x, y, z))
    top_count = len(verts)
    bot_i = len(verts)
    for y in ys:
        w = width_at(y)
        for j in range(nx + 1):
            x = -w + 2 * w * j / nx
            z = fn(x, y) + offset - thick
            verts.append((x, y, z))
    faces = []
    def idx_top(i, j):
        return top_i + i * (nx + 1) + j
    def idx_bot(i, j):
        return bot_i + i * (nx + 1) + j
    for i in range(ny):
        for j in range(nx):
            faces.append((idx_top(i, j), idx_top(i, j + 1), idx_top(i + 1, j + 1), idx_top(i + 1, j)))
            faces.append((idx_bot(i, j), idx_bot(i + 1, j), idx_bot(i + 1, j + 1), idx_bot(i, j + 1)))
    # paredes: lados y extremos
    for i in range(ny):
        for j in (0, nx):
            faces.append((idx_top(i, j), idx_top(i + 1, j), idx_bot(i + 1, j), idx_bot(i, j)))
    for i in (0, ny):
        for j in range(nx):
            faces.append((idx_top(i, j), idx_bot(i, j), idx_bot(i, j + 1), idx_top(i, j + 1)))
    ob = mesh_from_data(name, verts, faces, [mat], collection, smooth=True, sharp_deg=35.0)
    return ob

top_rim = add_panel("Body_TopRim", -0.036, 0.106, 0.052, 0.010, M_BODY, C_BODY, upward=True,
                    thick=0.0010, offset=0.0002, taper_rear=0.82, taper_front=0.88,
                    max_width_fn=lambda y: 0.95 * hull_params(y)[1])
top_panel = add_panel("Body_TopCover", -0.034, 0.104, 0.046, 0.006, M_TOPC, C_BODY, upward=True,
                      taper_rear=0.82, taper_front=0.88,
                      max_width_fn=lambda y: 0.95 * hull_params(y)[1])
front_spine = add_panel("Body_TopSpine", 0.076, 0.102, 0.011, 0.004, M_TOPC, C_BODY, upward=True,
                        thick=0.0012, offset=0.0022, taper_rear=0.80, taper_front=0.55,
                        max_width_fn=lambda y: 0.95 * hull_params(y)[1])
hood_ridge = add_panel("Body_HoodRidge", 0.110, 0.144, 0.008, 0.003, M_TOPC, C_BODY, upward=True,
                       thick=0.0010, offset=0.0018, taper_rear=0.90, taper_front=0.55, base_fn=hood_top,
                       max_width_fn=lambda y: 0.95 * hood_at(y)[0])
bottom_panel = add_panel("Body_BottomPlate", -0.030, 0.100, 0.034, 0.010, M_BOTTOMP, C_BODY,
                         upward=False, thick=0.0012, offset=0.0006, base_fn=hull_bottom, taper_rear=0.90, taper_front=0.92)

# Costura de la tapa de bateria (cinta oscura sobre la superficie)
def rounded_rect_outline(hx, hy, rc, n_corner=8):
    pts = []
    # esquina +x,+y
    corners = [
        (hx - rc, hy - rc, 0.0),
        (-(hx - rc), hy - rc, 90.0),
        (-(hx - rc), -(hy - rc), 180.0),
        (hx - rc, -(hy - rc), 270.0),
    ]
    for cx, cy, a0 in corners:
        for k in range(n_corner + 1):
            a = R(a0 + 90.0 * k / n_corner)
            pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    return pts

def ribbon_on_surface(name, outline, width, mat, collection, offset=0.0016):
    pts = list(outline)
    verts = []
    faces = []
    n = len(pts)
    for i in range(n):
        p = Vector((pts[i][0], pts[i][1], 0.0))
        q = Vector((pts[(i + 1) % n][0], pts[(i + 1) % n][1], 0.0))
        d = (q - p)
        if d.length < 1e-9:
            continue
        d.normalize()
        nrm = Vector((-d.y, d.x, 0.0))
        a = (p.x + nrm.x * width * 0.5, p.y + nrm.y * width * 0.5)
        b = (p.x - nrm.x * width * 0.5, p.y - nrm.y * width * 0.5)
        c = (q.x - nrm.x * width * 0.5, q.y - nrm.y * width * 0.5)
        e = (q.x + nrm.x * width * 0.5, q.y + nrm.y * width * 0.5)
        base = len(verts)
        for (x, y) in (a, b, c, e):
            verts.append((x, y, hull_top(x, y) + offset))
        faces.append((base, base + 1, base + 2, base + 3))
    return mesh_from_data(name, verts, faces, [mat], collection, smooth=False)

# contorno de la tapa de bateria, en planta
bat_outline_xy = [(0.0 + p[0], 0.026 + p[1]) for p in rounded_rect_outline(0.035, 0.046, 0.006, 10)]
battery_seam = ribbon_on_surface("Detail_BatterySeam", bat_outline_xy, 0.0006, M_DARK, C_DET, offset=0.0016)

# linea central tenue en la tapa delantera
for i in range(2):
    pass

# ----------------------------------------------------------------------------
# Brazos
# ----------------------------------------------------------------------------
ROTORS = {
    "FL": (-0.176,  0.134),
    "FR": ( 0.176,  0.134),
    "RL": (-0.176, -0.134),
    "RR": ( 0.176, -0.134),
}
ARM_ROOTS = {
    "FL": (-0.052,  0.070, 0.1035),
    "FR": ( 0.052,  0.070, 0.1035),
    "RL": (-0.052, -0.010, 0.1035),
    "RR": ( 0.052, -0.010, 0.1035),
}

def arm_ring(center, tangent, side, up, hw, hh, n=20, e=2.7):
    out = []
    for (x, z) in superellipse_pts(n, e):
        p = Vector(center) + side * (hw * x) + up * (hh * z)
        out.append(tuple(p))
    return out

def build_arm(key):
    sx, sy = ROTORS[key]
    rx, ry, rz = ARM_ROOTS[key]
    root = Vector((rx, ry, rz))
    motor = Vector((sx, sy, rz))
    d = motor - root
    tang = d.normalized()
    up = Vector((0, 0, 1))
    side = tang.cross(up)
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    up2 = side.cross(tang).normalized()
    rings = []
    steps = 10
    for i in range(steps + 1):
        t = i / steps
        c = root.lerp(motor, t)
        # cae ligeramente en el centro, sube al motor
        c.z += 0.0015 * math.sin(math.pi * t)
        hw = (0.0150 * (1 - t) + 0.0095 * t) + 0.0025 * math.exp(-((t - 0.05) / 0.18) ** 2)
        hh = (0.0072 * (1 - t) + 0.0048 * t) + 0.0018 * math.exp(-((t - 0.05) / 0.18) ** 2)
        rings.append(arm_ring(c, tang, side, up2, hw, hh, e=3.3))
    arm = loft_rings(f"Arm_{key}", rings, [M_ARM], C_ARMS, cap=True, smooth=True, sharp_deg=45.0)
    # bisagra de plegado (tambor vertical) cerca de la raiz
    th = 0.14
    hp = root.lerp(motor, th)
    hinge = cyl_axis(f"ArmHinge_{key}", 'Z', (hp.x, hp.y), (0.0940, 0.1120), 0.0165, [M_ARM], C_ARMS, n=32, bevel=0.0010)
    hinge_band = cyl_axis(f"ArmHingeBand_{key}", 'Z', (hp.x, hp.y), (0.1020, 0.1032), 0.0169, [M_DARK], C_ARMS, n=32)
    hinge_cap = cyl_axis(f"ArmHingeCap_{key}", 'Z', (hp.x, hp.y), (0.1110, 0.1128), 0.0062, [M_DMETAL], C_ARMS, n=24)
    # carenado de raiz, en color del casco
    ang = math.atan2(tang.y, tang.x)
    ellipsoid(f"ArmRoot_{key}", (root.x, root.y, root.z), (0.036, 0.017, 0.012), [M_BODY], C_ARMS, rot_z=ang)
    return arm, root, motor

ARMS_INFO = {}
for k in ROTORS:
    ARMS_INFO[k] = build_arm(k)

# ----------------------------------------------------------------------------
# Motores, patas, helices
# ----------------------------------------------------------------------------
def build_motor(key):
    cx, cy = ROTORS[key]
    zbase = 0.0885
    # base gris
    base_prof = [(zbase, 0.0193), (0.0990, 0.0193), (0.0992, 0.0187)]
    base = revolve_z(f"Motor_{key}_Base", cx, cy, base_prof, [M_ARM], C_PROP, n=44)
    # anillo naranja fino en la parte alta del motor (bajo la helice)
    ring = revolve_z(f"Motor_{key}_OrangeRing", cx, cy, [(0.1238, 0.0168), (0.1243, 0.0168)], [M_ORANGE_RING], C_PROP, n=44)
    # campana y eje
    can_prof = [
        (0.0998, 0.0186), (0.1040, 0.0186), (0.1042, 0.0190), (0.1165, 0.0190),
        (0.1168, 0.0166), (0.1238, 0.0166), (0.1241, 0.0152), (0.1244, 0.0080),
        (0.1295, 0.0080), (0.1298, 0.0052), (0.1352, 0.0052), (0.1354, 0.0028)
    ]
    can = revolve_z(f"Motor_{key}_Can", cx, cy, can_prof, [M_MOTOR], C_PROP, n=44)
    add_bevel(base, 0.0005, 2, 40)
    add_bevel(can, 0.0004, 2, 35)
    # patas
    zr = rz = 0.1035
    leg_x = cx + math.copysign(0.006, cx)
    leg_top = Vector((leg_x, cy, 0.0925))
    leg_bot = Vector((leg_x + math.copysign(0.002, cx), cy, 0.0080))
    rings = []
    for i in range(8):
        t = i / 7.0
        c = leg_top.lerp(leg_bot, t)
        hw = 0.0140 * (1 - t) + 0.0060 * t
        hd = 0.0120 * (1 - t) + 0.0055 * t
        # seccion en XY
        rings.append(ring_z(c.z, c.x, c.y, hw, hd, e=2.8, n=20))
    leg = loft_rings(f"Leg_{key}", rings, [M_ARM], C_PROP, cap=True, smooth=True, sharp_deg=45)
    foot_rings = [
        ring_z(0.0000, leg_bot.x, leg_bot.y, 0.0070, 0.0072, e=3.0, n=24),
        ring_z(0.0060, leg_bot.x, leg_bot.y, 0.0105, 0.0098, e=3.0, n=24),
        ring_z(0.0115, leg_bot.x, leg_bot.y, 0.0080, 0.0080, e=3.0, n=24),
    ]
    foot = loft_rings(f"Foot_{key}", foot_rings, [M_RUBBER], C_PROP, cap=True, smooth=True, sharp_deg=45)
    return base, can, leg, foot

MOTORS = {}
for k in ROTORS:
    MOTORS[k] = build_motor(k)

# ----------------------------------------------------------------------------
# Helices (2 palas, 267 mm de diametro, 147 mm de paso)
# ----------------------------------------------------------------------------
def airfoil_loop(chord, thick_ratio, n_half=9):
    xs = [0.0, 0.01, 0.03, 0.07, 0.14, 0.25, 0.40, 0.58, 0.78, 1.0]
    up = []
    for x in xs:
        yt = 5.0 * thick_ratio * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4)
        up.append((x, abs(yt)))
    lo = [(x, -y) for (x, y) in reversed(up[1:-1])]
    prof = up + lo
    pts = []
    for (x, z) in prof:
        pts.append(((x - 0.42) * chord, z * chord))
    return pts

def build_blade(name, r_start, r_end, station_list, mat, collection, base_z, sweep=0.004, pitch=0.147):
    rings = []
    for r in station_list:
        if r < r_start - 1e-9 or r > r_end + 1e-9:
            continue
        t = max(0.0, min(1.0, (r - 0.012) / (0.1335 - 0.012)))
        chord = 0.024 + 0.010 * math.sin(math.pi * min(1.0, t * 1.15)) - 0.009 * t ** 1.5
        chord = max(0.0045, chord)
        thick = 0.17 * (1 - t) + 0.11 * t
        beta = math.atan(pitch / (2.0 * math.pi * max(r, 0.015)))
        yoff = -sweep * max(0.0, (r - 0.035) / (0.1335 - 0.035)) ** 2
        loop = airfoil_loop(chord, thick)
        ring = []
        for (u, v) in loop:
            yy = u + yoff
            yy2 = yy * math.cos(beta) - v * math.sin(beta)
            zz2 = yy * math.sin(beta) + v * math.cos(beta)
            ring.append((r, yy2, base_z + zz2))
        rings.append(ring)
    if len(rings) < 2:
        return None
    return loft_rings(name, rings, [mat], collection, cap=True, smooth=True, sharp_deg=50.0)

PROP_ANGLES = {"FL": 20.0, "FR": 110.0, "RL": 75.0, "RR": 155.0}
PROP_OBJS = {}
for key, (mx, my) in ROTORS.items():
    hub_z = 0.1320
    e = empty(f"Prop_{key}", (mx, my, hub_z), C_PROP)
    # hub
    hub = revolve_z(f"Prop_{key}_Hub", 0.0, 0.0, [(-0.0045, 0.0125), (-0.0042, 0.0135), (0.0030, 0.0135), (0.0033, 0.0115), (0.0048, 0.0115), (0.0050, 0.0060)], [M_PROP], C_PROP, n=36)
    hub.location = (mx, my, hub_z)
    parent_keep_world(hub, e)
    screw = revolve_z(f"Prop_{key}_Screw", 0.0, 0.0, [(0.0048, 0.0050), (0.0056, 0.0050), (0.0058, 0.0020)], [M_METAL], C_PROP, n=24)
    screw.location = (mx, my, hub_z)
    parent_keep_world(screw, e)
    # dos palas
    stations_main = [0.012, 0.020, 0.030, 0.042, 0.056, 0.072, 0.088, 0.102, 0.115, 0.121]
    stations_tip = [0.121, 0.126, 0.130, 0.1335]
    objs = []
    for bi, ang in enumerate((0.0, 180.0)):
        # pala principal
        bm_main = build_blade(f"Prop_{key}_Blade{bi+1}", 0.012, 0.121, stations_main, M_PROP, C_PROP, 0.0)
        bm_tip = build_blade(f"Prop_{key}_Tip{bi+1}", 0.121, 0.1335, stations_tip, M_ORANGE, C_PROP, 0.0)
        for ob in (bm_main, bm_tip):
            if ob is None:
                continue
            ob.location = (mx, my, hub_z)
            ob.rotation_euler[2] = R(PROP_ANGLES[key] + ang)
            parent_keep_world(ob, e)
            objs.append(ob)
    PROP_OBJS[key] = e

# ----------------------------------------------------------------------------
# Gimbal
# ----------------------------------------------------------------------------
YAW_PIVOT = (0.0, 0.146, 0.105)
CAM_CZ = 0.060
g_yaw = empty("Gimbal_Yaw_Axis", YAW_PIVOT, C_RIG)
g_pitch = empty("Gimbal_Pitch_Axis", (0.0, 0.146, CAM_CZ), C_RIG, parent=g_yaw)
g_roll = empty("Gimbal_Roll_Axis", (0.0, 0.146, CAM_CZ), C_RIG, parent=g_pitch)

# Camara: modulo rectangular redondeado, alto, como el del Mavic 4 Pro (sin aro circular frontal)
cam_sections = [
    (0.124, 0.0200, 0.0260),
    (0.130, 0.0245, 0.0310),
    (0.146, 0.0265, 0.0340),
    (0.160, 0.0265, 0.0340),
    (0.168, 0.0260, 0.0330),
    (0.171, 0.0248, 0.0315),
]
rings = []
for (y, hw, hh) in cam_sections:
    rings.append(ring_y(y, 0.0, hw, CAM_CZ - hh, CAM_CZ + hh, e=4.2, n=36))
cam = loft_rings("Gimbal_CameraHousing", rings, [M_GIM], C_GIM, cap=True, smooth=True, sharp_deg=35.0)
parent_keep_world(cam, g_roll)

# placa frontal
face_rings = [
    ring_y(0.1688, 0.0, 0.0262, CAM_CZ - 0.0332, CAM_CZ + 0.0332, e=4.2, n=36),
    ring_y(0.1710, 0.0, 0.0252, CAM_CZ - 0.0320, CAM_CZ + 0.0320, e=4.2, n=36),
]
face = loft_rings("Gimbal_FacePlate", face_rings, [M_GIMFACE], C_GIM, cap=True, smooth=True, sharp_deg=35.0)
parent_keep_world(face, g_roll)

# marco cuadrado de la camara principal Hasselblad
main_plate_rings = [
    ring_y(0.1710, 0.0, 0.0168, 0.0735 - 0.0140, 0.0735 + 0.0140, e=4.5, n=32),
    ring_y(0.1726, 0.0, 0.0162, 0.0735 - 0.0134, 0.0735 + 0.0134, e=4.5, n=32),
]
main_plate = loft_rings("Gimbal_MainLensPlate", main_plate_rings, [M_GIMFACE], C_GIM, cap=True, smooth=True, sharp_deg=35.0)
parent_keep_world(main_plate, g_roll)

# soporte del gimbal: motor superior, arnés en C y ejes laterales
bridge = box("Gimbal_Mount", (0.0, 0.136, 0.1000), (0.040, 0.022, 0.008), [M_GIM], C_GIM, bevel=0.0020)
parent_keep_world(bridge, g_yaw)
top_motor = cyl_axis("Gimbal_TopMotor", 'Z', (0.0, 0.150), (0.0940, 0.1030), 0.0180, [M_MOTOR], C_GIM, n=40, bevel=0.0006)
parent_keep_world(top_motor, g_yaw)
for sx in (-1, 1):
    tag = "L" if sx < 0 else "R"
    bracket = box(f"Gimbal_CBracket_{tag}", (sx * 0.0310, 0.151, 0.0730), (0.0035, 0.0075, 0.0380), [M_GIM], C_GIM, bevel=0.0018)
    parent_keep_world(bracket, g_yaw)
    hub = cyl_axis(f"Gimbal_SideHub_{tag}", 'X', (0.146, CAM_CZ), (sx * 0.0280, sx * 0.0380), 0.0190, [M_DMETAL], C_GIM, n=36, bevel=0.0005)
    parent_keep_world(hub, g_pitch)
# pequeno sensor/punto entre las camaras
center_dot = cyl_axis("Gimbal_CenterDot", 'Y', (0.0, 0.0585), (0.1708, 0.1720), 0.0026, [M_GLASSBLUE], C_GIM, n=24)
parent_keep_world(center_dot, g_roll)

# Lentes
def lens(name, x, z, r_glass, r_barrel, y_front=0.1748, y_back=0.1680, glass_mat=None):
    y0, y1 = y_back, y_front
    barrel = cyl_axis(name + "_Barrel", 'Y', (x, z), (y0, y1), r_barrel, [M_DMETAL], C_GIM, n=40, bevel=0.0004)
    parent_keep_world(barrel, g_roll)
    inner = cyl_axis(name + "_Ring", 'Y', (x, z), (y_front - 0.0012, y_front), r_barrel * 0.88, [M_METAL], C_GIM, n=40)
    parent_keep_world(inner, g_roll)
    glass = cyl_axis(name + "_Glass", 'Y', (x, z), (y_front - 0.0020, y_front - 0.0002), r_glass, [glass_mat or M_GLASS], C_GIM, n=40)
    parent_keep_world(glass, g_roll)
    outer = torus_y(name + "_Bezel", (x, y_front + 0.0002, z), r_barrel, 0.0012, [M_DARK], C_GIM, n_major=36, n_minor=8)
    parent_keep_world(outer, g_roll)

lens("Lens_Hasselblad", 0.0, 0.0735, 0.0110, 0.0135, glass_mat=M_GLASS)
lens("Lens_MedTele", -0.0135, 0.0460, 0.0068, 0.0085, y_front=0.1744, glass_mat=M_GLASSBLUE)
lens("Lens_Tele", 0.0135, 0.0460, 0.0068, 0.0085, y_front=0.1744, glass_mat=M_GLASSBLUE)

# Texto HASSELBLAD en la cara frontal (normal +Y, lectura hacia -X)
front_M = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4()
hass_mat = Matrix.Translation((-0.004, 0.1712, 0.0882)) @ front_M
try:
    ht = make_text("Logo_Hasselblad", "HASSELBLAD", 0.0040, FONT_SEMI, M_TEXT, C_GIM, hass_mat, extrude=0.00012)
    parent_keep_world(ht, g_roll)
except Exception as ex:
    print("TEXT_HASS_ERR", repr(ex))

# ----------------------------------------------------------------------------
# Interior simplificado, basado en las fotos internas de FCC y el teardown de EE Times.
# No es un CAD oficial: es una reconstruccion para el modo rayos X del visor.
# ----------------------------------------------------------------------------
# Bateria 4S, 62 x 44 x 128 mm, en la parte trasera
batt_sections = [
    (-0.038, 0.0285, 0.0830, 0.1270),
    (-0.034, 0.0310, 0.0830, 0.1270),
    ( 0.085, 0.0310, 0.0830, 0.1270),
    ( 0.089, 0.0285, 0.0830, 0.1270),
]
batt_rings = [ring_y(y, 0.0, hw, zb, zt, e=3.2, n=28) for (y, hw, zb, zt) in batt_sections]
INT_Battery = loft_rings("INT_Battery", batt_rings, [M_CELL], C_INT, cap=True, smooth=True, sharp_deg=45.0)
for i, yy in enumerate((-0.006, 0.0257, 0.0573)):
    box(f"INT_Battery_CellDivider_{i}", (0.0, yy, 0.1050), (0.0630, 0.0020, 0.0440), [M_DARK], C_INT, bevel=0.0004)
box("INT_Battery_Label", (0.0, 0.0700, 0.1274), (0.0300, 0.0180, 0.0008), [M_INT_WHITE], C_INT, bevel=0.0003)
box("INT_Battery_Terminal", (0.0, 0.0895, 0.1050), (0.0220, 0.0060, 0.0140), [M_DARK], C_INT, bevel=0.0006)
for i, xx in enumerate((-0.006, 0.006)):
    box(f"INT_Battery_Pin_{i}", (xx, 0.0925, 0.1050), (0.0020, 0.0030, 0.0060), [M_METAL], C_INT, bevel=0.0002)

# Placa principal y electronica
INT_Board = box("INT_Mainboard", (0.0, 0.0600, 0.0760), (0.1000, 0.0500, 0.0040), [M_PCB], C_INT, bevel=0.0008)
for i, (xx, yy, sx, sy, sz) in enumerate((
        (-0.020, 0.047, 0.032, 0.019, 0.005),
        ( 0.020, 0.047, 0.032, 0.019, 0.005),
        ( 0.000, 0.070, 0.040, 0.011, 0.004))):
    box(f"INT_Board_Shield_{i}", (xx, yy, 0.0800 + sz * 0.5), (sx, sy, sz), [M_SHIELD], C_INT, bevel=0.0006)
for i, (xx, yy) in enumerate(((-0.032, 0.072), (-0.010, 0.072), (0.012, 0.072), (0.034, 0.072))):
    box(f"INT_Board_Chip_{i}", (xx, yy, 0.0788), (0.010, 0.008, 0.0016), [M_DARK], C_INT, bevel=0.0002)
box("INT_Board_Connector", (0.0, 0.0855, 0.0782), (0.030, 0.0040, 0.0030), [M_SHIELD], C_INT, bevel=0.0003)

# Ventilador y disipador
cyl_axis("INT_Fan_Housing", 'Z', (0.0, 0.1080), (0.0730, 0.0790), 0.0180, [M_FAN], C_INT, n=36, bevel=0.0004)
cyl_axis("INT_Fan_Hub", 'Z', (0.0, 0.1080), (0.0790, 0.0810), 0.0050, [M_DMETAL], C_INT, n=24)
for i in range(7):
    a = 2.0 * math.pi * i / 7.0
    box(f"INT_Fan_Blade_{i}", (0.010 * math.cos(a), 0.1080 + 0.010 * math.sin(a), 0.0802),
        (0.0120, 0.0032, 0.0012), [M_FAN], C_INT, rot_z=a, bevel=0.0002)
box("INT_Heatsink", (0.0, 0.0930, 0.0800), (0.0300, 0.0100, 0.0060), [M_SHIELD], C_INT, bevel=0.0006)
for i in range(5):
    xx = -0.012 + 0.006 * i
    box(f"INT_Heatsink_Fin_{i}", (xx, 0.0930, 0.0840), (0.0016, 0.0100, 0.0040), [M_SHIELD], C_INT, bevel=0.0002)

# Estators de los 4 motores de vuelo
for key, (mx, my) in ROTORS.items():
    revolve_z(f"INT_Motor_{key}_Stator", mx, my, [(0.1040, 0.0125), (0.1200, 0.0125)], [M_COPPER], C_INT, n=28)
    cyl_axis(f"INT_Motor_{key}_Magnet", 'Z', (mx, my), (0.1190, 0.1230), 0.0150, [M_DMETAL], C_INT, n=28, bevel=0.0004)

# Bobinas del gimbal (yaw, pitch, roll)
revolve_z("INT_Gimbal_YawCoil", 0.0, 0.1500, [(0.0960, 0.0120), (0.1010, 0.0120)], [M_COPPER], C_INT, n=28)
for sx, tag in ((-1, "L"), (1, "R")):
    cyl_axis(f"INT_Gimbal_PitchCoil_{tag}", 'X', (0.1460, CAM_CZ), (sx * 0.0290, sx * 0.0350), 0.0130, [M_COPPER], C_INT, n=28)
cyl_axis("INT_Gimbal_RollCoil", 'Y', (0.0, CAM_CZ), (0.1350, 0.1430), 0.0150, [M_COPPER], C_INT, n=28)

# Sensores y bobinas OIS dentro de la camara
INT_CamBoard = box("INT_Camera_PCB", (0.0, 0.1510, CAM_CZ), (0.0440, 0.0040, 0.0500), [M_PCB], C_INT, bevel=0.0006)
box("INT_Cam_MainSensor", (0.0, 0.1540, 0.0735), (0.0140, 0.0050, 0.0140), [M_DARK], C_INT, bevel=0.0004)
box("INT_Cam_MedTeleSensor", (-0.0135, 0.1540, 0.0460), (0.0090, 0.0040, 0.0090), [M_DARK], C_INT, bevel=0.0003)
box("INT_Cam_TeleSensor", (0.0135, 0.1540, 0.0460), (0.0090, 0.0040, 0.0090), [M_DARK], C_INT, bevel=0.0003)
cyl_axis("INT_Cam_MainOIS", 'Y', (0.0, 0.0735), (0.1590, 0.1650), 0.0075, [M_COPPER], C_INT, n=24)
cyl_axis("INT_Cam_MedTeleOIS", 'Y', (-0.0135, 0.0460), (0.1590, 0.1650), 0.0045, [M_COPPER], C_INT, n=20)
cyl_axis("INT_Cam_TeleOIS", 'Y', (0.0135, 0.0460), (0.1590, 0.1650), 0.0045, [M_COPPER], C_INT, n=20)
cyl_axis("INT_Cam_FocusZoom_Main", 'Y', (0.0, 0.0700), (0.1660, 0.1685), 0.0040, [M_COPPER], C_INT, n=18)
cyl_axis("INT_Cam_FocusZoom_Tele", 'Y', (0.0135, 0.0430), (0.1660, 0.1685), 0.0030, [M_COPPER], C_INT, n=18)

# La capa interior no sale en los renders exteriores. En el visor se activa en rayos X.
C_INT.hide_render = True

# ----------------------------------------------------------------------------
# Detalles del casco
# ----------------------------------------------------------------------------
# Ventilacion trasera (lamas)
vent_back = box("Detail_RearVent", (0.0, -0.0415, 0.0950), (0.050, 0.004, 0.014), [M_DARK], C_DET)
for i in range(7):
    x = -0.024 + 0.008 * i
    box(f"Detail_RearVentSlat_{i}", (x, -0.0435, 0.0950), (0.0035, 0.0025, 0.013), [M_DMETAL], C_DET)

# Puertos traseros USB-C / microSD
box("Detail_USBC", (0.006, -0.0410, 0.0790), (0.0100, 0.0025, 0.0040), [M_METAL], C_DET)
box("Detail_USBC_inner", (0.006, -0.0425, 0.0790), (0.0080, 0.0018, 0.0028), [M_DARK], C_DET)
box("Detail_microSD", (-0.014, -0.0410, 0.0850), (0.0110, 0.0025, 0.0018), [M_METAL], C_DET)
box("Detail_microSD_inner", (-0.014, -0.0425, 0.0850), (0.0090, 0.0018, 0.0010), [M_DARK], C_DET)

# Ventanilla LiDAR delantera (pequena, centrada en el morro)
lidar = cyl_axis("Detail_LiDAR", 'Y', (0.0, 0.1010), (0.1462, 0.1478), 0.0048, [M_GLASS], C_DET, n=28, bevel=0.0004)

# Sensores de vision delanteros sobre la visera del morro (dos discos negros grandes)
for sx in (-0.034, 0.034):
    sy = 0.114
    zt = hood_top(sx, sy)
    ring = cyl_axis(f"Detail_FrontSensorRing_{sx:+.3f}", 'Z', (sx, sy), (zt - 0.0050, zt + 0.0012), 0.0115, [M_DMETAL], C_DET, n=36, bevel=0.0004)
    glass = cyl_axis(f"Detail_FrontSensor_{sx:+.3f}", 'Z', (sx, sy), (zt - 0.0002, zt + 0.0024), 0.0090, [M_GLASS], C_DET, n=36)

# Sensores traseros
for sx in (-0.026, 0.026):
    zt = 0.088
    ob = cyl_axis(f"Detail_RearSensor_{sx:+.3f}", 'Y', (sx, zt), (-0.0405, -0.0465), 0.0060, [M_GLASS], C_DET, n=32)
# Sensores de vision inferiores delanteros (dos, con aro)
for sx in (-0.026, 0.026):
    y = 0.098
    zb = hull_bottom(sx, y) - 0.0006
    ring = cyl_axis(f"Detail_DownSensorRing_{sx:+.3f}", 'Z', (sx, y), (zb - 0.0012, zb + 0.0004), 0.0100, [M_DMETAL], C_DET, n=32, bevel=0.0004)
    glass = cyl_axis(f"Detail_DownSensor_{sx:+.3f}", 'Z', (sx, y), (zb - 0.0022, zb - 0.0004), 0.0072, [M_GLASS], C_DET, n=32)

# Faro auxiliar inferior (aro amarillo)
y_light = 0.030
zb = hull_bottom(0.0, y_light) - 0.0015
cyl_axis("Detail_AuxLight_Ring", 'Z', (0.0, y_light), (zb - 0.0015, zb), 0.0100, [M_ORANGE], C_DET, n=40)
cyl_axis("Detail_AuxLight", 'Z', (0.0, y_light), (zb - 0.0005, zb + 0.0010), 0.0072, [M_LED_W], C_DET, n=40)

# Rejillas inferiores
for side in (-1, 1):
    for k in range(6):
        yy = 0.060 + 0.010 * k
        box(f"Detail_BottomVent_{side:+d}_{k}", (side * 0.018, yy, hull_bottom(side * 0.018, yy) - 0.0038), (0.020, 0.0030, 0.0012), [M_DARK], C_DET)

# Boton de encendido y LEDs en la tapa trasera
by = -0.006
bz = hull_top(0.0, by) + 0.0018
cyl_axis("Detail_PowerButton_Ring", 'Z', (0.0, by), (bz, bz + 0.0018), 0.0065, [M_METAL], C_DET, n=32)
cyl_axis("Detail_PowerButton", 'Z', (0.0, by), (bz + 0.0010, bz + 0.0024), 0.0048, [M_DARK], C_DET, n=32)
for i in range(4):
    xx = -0.0135 + 0.009 * i
    yy = 0.008
    zz = hull_top(xx, yy) + 0.0018
    cyl_axis(f"Detail_BatteryLED_{i}", 'Z', (xx, yy), (zz, zz + 0.0010), 0.0016, [M_LED_B if i < 2 else M_LED_W], C_DET, n=20)

# Tornillos del borde inferior
screw_positions = [(sx, yy) for sx in (-0.030, 0.030) for yy in (-0.022, 0.008, 0.038, 0.068, 0.098)]
for i, (sx, yy) in enumerate(screw_positions):
    zc = hull_bottom(sx, yy)
    cyl_axis(f"Detail_ScrewBottom_{i}", 'Z', (sx, yy), (zc - 0.0030, zc - 0.0005), 0.0015, [M_METAL], C_DET, n=16)

# pestillos de bateria vistos desde abajo
for sx, tag in ((-1, "L"), (1, "R")):
    yy = -0.018
    zc = hull_bottom(sx * 0.030, yy)
    box(f"Detail_BottomLatch_{tag}", (sx * 0.030, yy, zc - 0.0013), (0.0070, 0.0220, 0.0040),
        [M_DMETAL], C_DET, bevel=0.0010)

# Marca DJI en la tapa superior (lectura normal, +X a la derecha)
logo_z = hull_top(0.0, -0.028) + 0.0020
try:
    logo = make_text("Logo_DJI", "dji", 0.0160, FONT_BOLD, M_TEXT, C_DET,
                     Matrix.Translation((0.0, -0.028, logo_z)), extrude=0.00012, spacing=0.95)
except Exception as ex:
    print("TEXT_DJI_ERR", repr(ex))

# Logotipo MAVIC 4 PRO en los brazos traseros (opcional, pequeno)
# Se coloca sobre el brazo, alineado con su direccion.
def arm_text(key, text):
    rx, ry, rz = ARM_ROOTS[key]
    mx, my = ROTORS[key]
    dx, dy = mx - rx, my - ry
    ang = math.atan2(dy, dx)
    mid = Vector(((rx + mx) * 0.5, (ry + my) * 0.5, 0.1035))
    # normal arriba; X local en la direccion del brazo; Y local = Z x X
    X = Vector((math.cos(ang), math.sin(ang), 0.0))
    Z = Vector((0, 0, 1))
    Y = Z.cross(X)
    M = Matrix(((X.x, Y.x, Z.x, mid.x), (X.y, Y.y, Z.y, mid.y), (X.z, Y.z, Z.z, mid.z + 0.0115), (0, 0, 0, 1)))
    try:
        return make_text(f"Logo_{key}", text, 0.0052, FONT_SEMI, M_TEXT, C_DET, M, extrude=0.00008, spacing=1.0)
    except Exception as ex:
        print("TEXT_ARM_ERR", key, repr(ex))
        return None

arm_text("RL", "MAVIC 4 PRO")
arm_text("RR", "MAVIC 4 PRO")

# ----------------------------------------------------------------------------
# Estudio y camaras
# ----------------------------------------------------------------------------
# Suelo
bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0, 0, 0))
floor = bpy.context.active_object
floor.name = "Studio_Floor"
for c in floor.users_collection:
    c.objects.unlink(floor)
STUDIO.objects.link(floor)
floor.data.materials.append(M_FLOOR)

# Luces de area
def area_light(name, loc, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.shape = 'DISK'
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    STUDIO.objects.link(ob)
    direction = Vector((0, 0.03, 0.08)) - Vector(loc)
    ob.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return ob

area_light("Studio_Key", (0.75, 0.70, 1.25), 65, 1.4, (1.0, 0.97, 0.93))
area_light("Studio_Fill", (-1.1, 0.25, 0.9), 24, 1.6, (0.90, 0.95, 1.0))
area_light("Studio_Rim", (0.10, -1.25, 1.10), 50, 1.0, (0.92, 0.96, 1.0))
bottom_light = area_light("Studio_Bottom", (0.0, 0.03, -0.75), 30, 1.2, (0.92, 0.96, 1.0))
bottom_light.hide_render = True

# Mundo
world = bpy.data.worlds.get("M4_World") or bpy.data.worlds.new("M4_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.70, 0.72, 0.75, 1.0)
    bg.inputs[1].default_value = 0.22
scene.world = world

# Camaras
def make_camera(name, loc, target, lens=55.0, ortho=None, res=(1100, 850)):
    cd = bpy.data.cameras.new(name)
    if ortho is not None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    STUDIO.objects.link(ob)
    if target is not None:
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    elif ortho is not None and abs(loc[0]) < 1e-6 and abs(loc[1]) < 1e-6:
        ob.rotation_euler = (0, 0, 0)
    return ob

cam_3q = make_camera("Cam_3Q", (0.48, 0.70, 0.44), (0.0, 0.0, 0.070), lens=45.0)
cam_top = make_camera("Cam_Top", (0.0, 0.0, 1.30), (0.0, 0.0, 0.0), ortho=0.72)
cam_front = make_camera("Cam_Front", (0.0, 1.30, 0.070), (0.0, 0.0, 0.070), ortho=0.72)
cam_rear = make_camera("Cam_Rear", (0.0, -1.30, 0.070), (0.0, 0.0, 0.070), ortho=0.72)
cam_side = make_camera("Cam_Side", (1.30, 0.0, 0.070), (0.0, 0.0, 0.070), ortho=0.72)
cam_bottom = make_camera("Cam_Bottom", (0.0, 0.015, -1.30), (0.0, 0.015, 0.0), ortho=0.72)

# ----------------------------------------------------------------------------
# Render
# ----------------------------------------------------------------------------
scene.render.engine = 'CYCLES'
try:
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = 'OPTIX'
    pref.refresh_devices()
    for d in pref.devices:
        d.use = (d.type == 'OPTIX')
    scene.cycles.device = 'GPU'
except Exception as ex:
    print("CYCLES_ERR", repr(ex))
scene.cycles.samples = 48
scene.cycles.use_denoising = True
try:
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
except Exception:
    pass
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex:
    print("VIEW_ERR", repr(ex))
scene.view_settings.exposure = 0.0
scene.render.resolution_x = 1100
scene.render.resolution_y = 850
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.render.filepath = os.path.join(RENDER_DIR, "v0_3q.png")
scene.camera = cam_3q

# Guardar
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("BUILD_OK objects", len([o for o in bpy.data.objects if o.type == 'MESH']))

# Previsualizacion
def render_view(cam, path, res=(1100, 850), underside=False):
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = path
    floor.hide_render = underside
    bottom_light.hide_render = not underside
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print("RENDER", path)
    floor.hide_render = False
    bottom_light.hide_render = True

render_view(cam_top, os.path.join(RENDER_DIR, "v1_top.png"), (1100, 850))
render_view(cam_3q, os.path.join(RENDER_DIR, "v1_3q.png"), (1100, 850))
render_view(cam_front, os.path.join(RENDER_DIR, "v1_front.png"), (1100, 850))
render_view(cam_side, os.path.join(RENDER_DIR, "v1_side.png"), (1100, 850))
render_view(cam_rear, os.path.join(RENDER_DIR, "v1_rear.png"), (1100, 850))
render_view(cam_bottom, os.path.join(RENDER_DIR, "v1_bottom.png"), (1100, 850), underside=True)
scene.camera = cam_3q
scene.render.resolution_x, scene.render.resolution_y = 1100, 850
scene.render.filepath = os.path.join(RENDER_DIR, "v1_3q.png")
floor.hide_render = False
bottom_light.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("DONE")
