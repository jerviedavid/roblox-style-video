# GLB Environment Assets

Place generated or downloaded glTF 2.0 environment files in this folder or in the appropriate asset category folders.

## Suburban house starter set

Save the generated starter environment as:

```
assets/environments/suburban_house_environment.glb
```

The Blender renderer auto-selects this file when the episode or shot uses `"backdrop": "suburban_house"`, or you can select it explicitly with:

```bash
node scripts/render_preview.mjs --spec ./my-episode/episode.json --out-dir ./my-episode/assets --backend blender --environment-glb ./assets/environments/suburban_house_environment.glb
```

## Multiple GLBs in one scene

Use `environment.assets[]` to compose a location from separate GLB files. Every entry is one placed instance; the same GLB path can be repeated with different IDs and transforms to place the same tree, lamp, chair, or prop many times.

```json
{
  "environment": {
    "assets": [
      {
        "id": "house",
        "glb": "assets/environments/suburban_house_environment.glb",
        "position": [0, -0.86, 0],
        "rotation": [0, 0, 0],
        "scale": 1
      },
      {
        "id": "car",
        "glb": "assets/vehicles/sports_car.glb",
        "position": [3, -0.86, 1.2],
        "rotation": [0, -25, 0],
        "scale": 1
      },
      {
        "id": "tree-left",
        "glb": "assets/props/oak_tree.glb",
        "position": [-7, -0.86, -2],
        "rotation": [0, 15, 0],
        "scale": [1.2, 1.2, 1.2]
      },
      {
        "id": "tree-right",
        "glb": "assets/props/oak_tree.glb",
        "position": [7, -0.86, -2],
        "rotation": [0, -10, 0],
        "scale": 1.1
      }
    ],
    "camera": {
      "position": [0, 4, 10.5],
      "target": [0, 2, -1.4],
      "fovFactor": 2.0
    }
  }
}
```

- `id` is a stable instance name. Use different IDs when placing the same GLB more than once.
- `glb` is relative to the episode JSON file first, then the project root, or can be an absolute path.
- `position` is `[x, y, z]` in project coordinates: +X right, +Y up, +Z toward the camera.
- `rotation` is `[x, y, z]` in degrees using those same project axes. Rotation around Y is the normal upright yaw.
- `scale` accepts one positive number or three positive axis scales.
- Each asset is imported as a separate hierarchy, with its PBR material setup retained.

### Per-shot set dressing

Episode-level and shot-level `assets[]` are merged by `id`. A shot entry with an ID matching an episode asset overrides that asset's transform/path; a new ID adds another placed object. Set `"replaceAssets": true` on a shot's `environment` to replace the entire episode list, or use `"removeAssets": ["tree-right"]` to remove selected IDs for that shot.

The previous single-GLB form (`environment.glb`, `environment.path`, or `environment: "file.glb"`) remains supported. The `--environment-glb <path>` CLI option intentionally overrides the scene with one GLB.

See [`examples/environment-composition/scene.json`](../../examples/environment-composition/scene.json) for a complete composition example. Replace example car/tree paths with GLB files that exist in your own asset folders.

The generated suburban house is a stylized-realistic exterior set with PBR material factors. It is not a photogrammetric or fully image-textured photorealistic environment, and it does not include an interior walkthrough.
