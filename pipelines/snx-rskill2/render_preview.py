"""Fast low-resolution Eevee preview renderer, launched inside Blender."""

import os
import sys

import bpy


args = sys.argv[sys.argv.index("--") + 1 :]
start, end, step = map(int, args[:3])
output_dir = os.path.abspath(os.path.expanduser(args[3]))
percentage = int(args[4])
if step < 1:
    raise ValueError("Preview frame step must be positive.")
if not 1 <= percentage <= 100:
    raise ValueError("Preview resolution percentage must be from 1 to 100.")

os.makedirs(output_dir, exist_ok=True)
scene = bpy.context.scene
render = scene.render
render.engine = "BLENDER_EEVEE_NEXT"
render.resolution_percentage = percentage
render.use_persistent_data = True
render.image_settings.file_format = "JPEG"
render.image_settings.quality = 93
render.use_motion_blur = False

eevee = scene.eevee
eevee.taa_render_samples = 1
eevee.use_raytracing = False
eevee.use_fast_gi = False
eevee.use_volumetric_shadows = False

print(
    f"FAST PREVIEW Eevee: {percentage}% resolution, 1 sample, "
    f"frames {start}-{end} step {step}",
    flush=True,
)
for frame in range(start, end + 1, step):
    output = os.path.join(output_dir, f"f_{frame:04d}.jpg")
    if os.path.exists(output):
        continue
    scene.frame_set(frame)
    render.filepath = output
    bpy.ops.render.render(write_still=True)
print("Fast preview frames complete.", flush=True)
