import bpy

def list_scene_objects():
    print(f"Scene: {bpy.context.scene.name}")
    for obj in bpy.context.scene.objects:
        print(f"Object: {obj.name}, Type: {obj.type}, Location: {obj.location[:]}, Scale: {obj.scale[:]}")

if __name__ == "__main__":
    list_scene_objects()
