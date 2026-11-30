import bpy
import bmesh
import math
import mathutils
import os

def build_cama_unit():
    coll_name = 'CAMA_Unit_01'
    if coll_name in bpy.data.collections:
        coll = bpy.data.collections[coll_name]
        for obj in list(coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    else:
        coll = bpy.data.collections.new(coll_name)
        bpy.context.scene.collection.children.link(coll)

    def link_to_collection(obj):
        for c in obj.users_collection:
            c.objects.unlink(obj)
        coll.objects.link(obj)

    IN = 0.0254
    size_xy = 24.0 * IN
    half_sz = size_xy / 2.0
    rail_w = 1.5 * IN
    rail_h = 3.0 * IN

    wood_mat = bpy.data.materials.get("Poplar_Wood")
    if not wood_mat:
        wood_mat = bpy.data.materials.new(name="Poplar_Wood")
        wood_mat.use_nodes = True
        bsdf = wood_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs['Base Color'].default_value = (0.85, 0.78, 0.65, 1.0)
            bsdf.inputs['Roughness'].default_value = 0.4

    velvet_mat = bpy.data.materials.get("Velvet_Cushion")
    if not velvet_mat:
        velvet_mat = bpy.data.materials.new(name="Velvet_Cushion")
        velvet_mat.use_nodes = True
        bsdf = velvet_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs['Base Color'].default_value = (0.05, 0.12, 0.25, 1.0)
            bsdf.inputs['Roughness'].default_value = 0.6
            if 'Sheen Weight' in bsdf.inputs:
                bsdf.inputs['Sheen Weight'].default_value = 0.8
            elif 'Sheen' in bsdf.inputs:
                bsdf.inputs['Sheen'].default_value = 0.8

    steel_mat = bpy.data.materials.get("Dark_Steel")
    if not steel_mat:
        steel_mat = bpy.data.materials.new(name="Dark_Steel")
        steel_mat.use_nodes = True
        bsdf = steel_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs['Base Color'].default_value = (0.15, 0.15, 0.15, 1.0)
            bsdf.inputs['Metallic'].default_value = 0.95
            bsdf.inputs['Roughness'].default_value = 0.3

    def add_box_object(name, loc, dims, mat):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = dims
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if mat and obj.data.materials:
            obj.data.materials[0] = mat
        elif mat:
            obj.data.materials.append(mat)
        link_to_collection(obj)
        return obj

    # 1. Poplar_Frame
    objs_to_join = []
    dx = rail_w
    dy = size_xy
    dz = rail_h
    loc = (-half_sz + rail_w/2.0, 0, rail_h/2.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = (dx, dy, dz)
    objs_to_join.append(o)

    loc = (half_sz - rail_w/2.0, 0, rail_h/2.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = (dx, dy, dz)
    objs_to_join.append(o)

    dx = size_xy - (2 * rail_w)
    dy = rail_w
    dz = rail_h
    loc = (0, -half_sz + rail_w/2.0, rail_h/2.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = (dx, dy, dz)
    objs_to_join.append(o)

    loc = (0, half_sz - rail_w/2.0, rail_h/2.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = (dx, dy, dz)
    objs_to_join.append(o)

    brace_w = 1.5 * IN
    dx = size_xy - (2 * rail_w)
    dy = brace_w
    dz = rail_h
    loc = (0, 0, rail_h/2.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = (dx, dy, dz)
    objs_to_join.append(o)

    dx = brace_w
    dy = size_xy - (2 * rail_w)
    loc = (0, 0, rail_h/2.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = (dx, dy, dz)
    objs_to_join.append(o)

    bpy.ops.object.select_all(action='DESELECT')
    for o in objs_to_join:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs_to_join[0]
    bpy.ops.object.join()
    
    frame_obj = bpy.context.active_object
    frame_obj.name = 'Poplar_Frame'
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if frame_obj.data.materials:
        frame_obj.data.materials[0] = wood_mat
    else:
        frame_obj.data.materials.append(wood_mat)
    link_to_collection(frame_obj)

    # 2. Plywood_Base
    ply_sz = 23.5 * IN
    ply_thick = 0.5 * IN
    ply_obj = add_box_object('Plywood_Base', (0, 0, rail_h - ply_thick/2.0), (ply_sz, ply_sz, ply_thick), wood_mat)

    # 3. Foam_Cushion
    cush_sz = 24.0 * IN
    cush_thick = 3.0 * IN
    z_bottom = rail_h
    cush_obj = add_box_object('Foam_Cushion', (0, 0, z_bottom + cush_thick/2.0), (cush_sz, cush_sz, cush_thick), velvet_mat)
    
    bpy.ops.object.select_all(action='DESELECT')
    cush_obj.select_set(True)
    bpy.context.view_layer.objects.active = cush_obj
    bpy.ops.object.mode_set(mode='EDIT')
    
    bm = bmesh.from_mesh(cush_obj.data)
    z_top = z_bottom + cush_thick
    top_edges = [e for e in bm.edges if abs(e.verts[0].co.z - z_top) < 0.001 and abs(e.verts[1].co.z - z_top) < 0.001]
    bmesh.ops.bevel(bm, geom=top_edges, offset=0.35 * IN, segments=3, profile=0.5)
    bmesh.update_mesh(cush_obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    for poly in cush_obj.data.polygons:
        poly.use_smooth = True

    # 4. Alligator_Clips
    clip_l = 3.0 * IN
    clip_w = 1.0 * IN
    clip_h = 0.4 * IN
    
    clip_objs = []
    clip_objs.append(add_box_object('Clip_F', (0, -half_sz + clip_w/2.0, clip_h/2.0), (clip_l, clip_w, clip_h), steel_mat))
    clip_objs.append(add_box_object('Clip_B', (0, half_sz - clip_w/2.0, clip_h/2.0), (clip_l, clip_w, clip_h), steel_mat))
    clip_objs.append(add_box_object('Clip_L', (-half_sz + clip_w/2.0, 0, clip_h/2.0), (clip_w, clip_l, clip_h), steel_mat))
    clip_objs.append(add_box_object('Clip_R', (half_sz - clip_w/2.0, 0, clip_h/2.0), (clip_w, clip_l, clip_h), steel_mat))

    bpy.ops.object.select_all(action='DESELECT')
    for co in clip_objs:
        co.select_set(True)
    bpy.context.view_layer.objects.active = clip_objs[0]
    bpy.ops.object.join()
    
    clips_obj = bpy.context.active_object
    clips_obj.name = 'Alligator_Clips'
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if clips_obj.data.materials:
        clips_obj.data.materials[0] = steel_mat
    else:
        clips_obj.data.materials.append(steel_mat)
    link_to_collection(clips_obj)

    os.makedirs("/Users/markhansen/dev/cama/blender", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/Users/markhansen/dev/cama/blender/cama_modular_unit.blend")
    print("CAMA unit built successfully and saved!")

if __name__ == "__main__":
    build_cama_unit()
