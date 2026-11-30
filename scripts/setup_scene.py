import bpy
import os

def setup_scene():
    # 1. Delete the default Cube if it exists
    if "Cube" in bpy.data.objects:
        bpy.data.objects["Cube"].select_set(True)
        bpy.ops.object.delete()

    # 2. Set unit system to Imperial (Inches)
    bpy.context.scene.unit_settings.system = 'IMPERIAL'
    bpy.context.scene.unit_settings.length_unit = 'INCHES'

    # 3. Enable Metal GPU Compute for Cycles rendering
    bpy.context.scene.render.engine = 'CYCLES'
    cycles_prefs = bpy.context.preferences.addons['cycles'].preferences
    cycles_prefs.compute_device_type = 'METAL'
    cycles_prefs.get_devices()

    # Enable all Metal devices found
    for device in cycles_prefs.devices:
        if device.type == 'METAL':
            device.use = True

    bpy.context.scene.cycles.device = 'GPU'

    # 4. Save scene
    os.makedirs("/Users/markhansen/dev/cama/blender", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/Users/markhansen/dev/cama/blender/cama_modular_unit.blend")
    print("Scene setup complete and saved successfully.")

if __name__ == "__main__":
    setup_scene()
