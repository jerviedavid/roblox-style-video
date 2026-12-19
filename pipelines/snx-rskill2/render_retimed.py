"""Render a complete source frame range evenly across a fixed output duration."""

import os
import sys
import time

import bpy


args = sys.argv[sys.argv.index("--") + 1 :]
source_start, source_end, output_frames = map(int, args[:3])
output_dir = os.path.abspath(os.path.expanduser(args[3]))
percentage = int(args[4]) if len(args) > 4 else 100

if source_start < 1 or source_end < source_start:
    raise ValueError("Source frame range must be positive and ordered.")
if output_frames < 2:
    raise ValueError("At least two output frames are required.")
if not 1 <= percentage <= 100:
    raise ValueError("Resolution percentage must be from 1 to 100.")

os.makedirs(output_dir, exist_ok=True)
scene = bpy.context.scene
render = scene.render
render.engine = "BLENDER_EEVEE_NEXT"
render.resolution_percentage = percentage
render.use_persistent_data = True
render.image_settings.file_format = "JPEG"
render.image_settings.quality = 95
render.use_motion_blur = False

eevee = scene.eevee
eevee.taa_render_samples = 1
eevee.use_raytracing = False
eevee.use_fast_gi = False
eevee.use_volumetric_shadows = False

started = time.monotonic()
print(
    f"Retiming source frames {source_start}-{source_end} into "
    f"{output_frames} output frames at {percentage}% resolution.",
    flush=True,
)

for index in range(output_frames):
    source_frame = round(
        source_start + index * (source_end - source_start) / (output_frames - 1)
    )
    output = os.path.join(output_dir, f"f_{index + 1:04d}.jpg")
    if not os.path.exists(output):
        scene.frame_set(source_frame)
        render.filepath = output
        bpy.ops.render.render(write_still=True)
    if (index + 1) % 10 == 0 or index + 1 == output_frames:
        elapsed = time.monotonic() - started
        print(
            f"Rendered {index + 1}/{output_frames} frames "
            f"({elapsed:.1f}s elapsed).",
            flush=True,
        )

print("Retimed render complete.", flush=True)
