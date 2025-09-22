bl_info = {
    "name": "Send Render to ComfyUI",
    "author": "ChatGPT Example",
    "version": (1, 0),
    "blender": (2, 93, 0),
    "location": "View3D > Sidebar > ComfyUI Tab",
    "description": "Renders and sends the composite image in base64 to ComfyUI",
    "warning": "",
    "wiki_url": "",
    "tracker_url": "",
    "category": "Render"
}

import bpy
import requests
import base64
import os

class RENDER_OT_send_to_comfyui(bpy.types.Operator):
    """Render scene and send to ComfyUI in base64"""
    bl_idname = "render.send_to_comfyui"
    bl_label = "Render & Send to ComfyUI"
    bl_options = {'REGISTER'}

    def execute(self, context):

        # 1. Render the current scene
        bpy.ops.render.render()

        # 2. Access the final composited result
        #    By default, Blender stores the render in an image named "Render Result".
        render_result = bpy.data.images.get("Render Result")
        if not render_result:
            self.report({'ERROR'}, "No 'Render Result' image found after render.")
            return {'CANCELLED'}

        # 3. Save the composite result as a temporary file
        temp_path = os.path.join(bpy.app.tempdir, "temp_comfyui.png")
        render_result.save_render(temp_path)

        # 4. Convert this image to base64
        with open(temp_path, "rb") as f:
            img_data = f.read()
            img_b64 = base64.b64encode(img_data).decode('utf-8')

        # 5. POST that base64 image to ComfyUI. 
        #    Adjust the URL or JSON body to what your ComfyUI node expects.
        #    For example, if your node is "LoadImageFromBase64" looking for a key "data",
        #    and your server is simply listening on /load_main_render or 127.0.0.1:8888/execution:
        url = "http://127.0.0.1:8888/179"  # or wherever it needs to go
        payload = {
            "data": img_b64
        }

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            self.report({'INFO'}, f"Sent render to ComfyUI. Response: {response.text}")
        except requests.exceptions.RequestException as e:
            self.report({'ERROR'}, f"Failed to send image: {e}")
            return {'CANCELLED'}

        return {'FINISHED'}


class VIEW3D_PT_send_to_comfyui(bpy.types.Panel):
    """Panel to show our button in the 3D View"""
    bl_label = "ComfyUI"
    bl_idname = "VIEW3D_PT_send_comfyui"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "ComfyUI"

    def draw(self, context):
        layout = self.layout
        layout.operator("render.send_to_comfyui", text="Render & Send to ComfyUI")


def register():
    bpy.utils.register_class(RENDER_OT_send_to_comfyui)
    bpy.utils.register_class(VIEW3D_PT_send_to_comfyui)


def unregister():
    bpy.utils.unregister_class(VIEW3D_PT_send_to_comfyui)
    bpy.utils.unregister_class(RENDER_OT_send_to_comfyui)


if __name__ == "__main__":
    register()