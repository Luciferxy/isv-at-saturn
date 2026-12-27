"""blender -b Saturn_ISV.blend --python 4_render.py -- CAM_Hero out.png width samples [frame]"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; S = next(s for s in bpy.data.scenes if a[0] in s.objects)
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
S.camera = bpy.data.objects[a[0]]; w = int(a[2]); S.render.resolution_x, S.render.resolution_y = w, w * 9 // 16; S.render.resolution_percentage = 100
S.cycles.samples = int(a[3]); S.frame_set(int(a[4]) if len(a) > 4 else 1); S.render.filepath = os.path.abspath(a[1])
if w < 2500: S.cycles.adaptive_threshold = .03; S.render.image_settings.color_depth = '8'
bpy.ops.render.render(write_still=True, scene=S.name)
