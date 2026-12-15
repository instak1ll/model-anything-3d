"""Blender-side startup helper for the model-anything-3d bridge.

Launched with:
    blender --addons <addon> --python blender_start.py

It enables the MCP for Blender add-on and asks it to start its socket server.
The bridge then connects to the socket on port 9876.
"""
import os
import bpy
import addon_utils

preferred = os.environ.get("MODEL_ANYTHING_BLENDER_ADDON", "blender_mcp")
matches = []
try:
    for module in addon_utils.modules(refresh=True):
        info = getattr(module, "bl_info", {}) or {}
        if info.get("name") == "MCP for Blender":
            matches.append((tuple(info.get("version", (0, 0, 0))), module.__name__))
except Exception as exc:
    print("[model-anything-3d] could not enumerate add-ons:", repr(exc))
matches.sort(reverse=True)
if matches:
    addon_name = matches[0][1]
    print("[model-anything-3d] found MCP for Blender add-on:", addon_name, matches[0][0])
else:
    addon_name = preferred
    print("[model-anything-3d] no installed MCP add-on found; trying:", addon_name)

try:
    addon_utils.enable(addon_name, default_set=True, persistent=True)
except Exception as exc:
    print("[model-anything-3d] add-on enable failed:", repr(exc))

# The upstream add-on starts automatically; older builds use scene properties.
try:
    scene = bpy.context.scene
    for prop in ("blendermcp_auto_start_server", "blendermcp_port"):
        if hasattr(scene, prop):
            if prop.endswith("port"):
                setattr(scene, prop, int(os.environ.get("BLENDER_PORT", "9876")))
            else:
                setattr(scene, prop, True)
except Exception as exc:
    print("[model-anything-3d] scene config failed:", repr(exc))

print("[model-anything-3d] Blender", bpy.app.version_string, "ready")
