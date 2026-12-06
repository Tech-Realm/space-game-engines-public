"""Blender headless: build (or open) a scene and export a game-ready GLB.
usage: blender -b [scene.blend] --python export_glb.py -- out.glb [--demo] [--apply-scale]"""
import bpy, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "out.glb"
if "--demo" in argv:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.5))
    crate = bpy.context.active_object; crate.name = "crate"
    mat = bpy.data.materials.new("crate_mat"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.45, 0.1, 1)
    crate.data.materials.append(mat)
    bpy.ops.mesh.primitive_plane_add(size=6); bpy.context.active_object.name = "ground"
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(1.5, 0, 0.3)); bpy.ops.object.shade_smooth()
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        o.select_set(True)
if "--apply-scale" in argv:
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True)
print("EXPORTED", out)
