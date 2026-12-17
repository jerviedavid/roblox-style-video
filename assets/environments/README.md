# GLB Environment Assets

Place generated or downloaded glTF 2.0 environment files in this folder.

## Suburban house starter set

Save the generated asset as:

```
assets/environments/suburban_house_environment.glb
```

The Blender renderer auto-selects this file when the episode or shot uses `"backdrop": "suburban_house"`, or you can select it explicitly with:

```bash
node scripts/render_preview.mjs --spec ./my-episode/episode.json --out-dir ./my-episode/assets --backend blender --environment-glb ./assets/environments/suburban_house_environment.glb
```

The GLB is imported through Blender's glTF 2.0 importer. Its mesh hierarchy and glTF PBR material factors are retained. The renderer keeps the existing SDF renderer as the default and as the fallback when Blender or the GLB file is unavailable.

## Episode JSON

You can also select an environment per episode:

```json
{
  "environment": {
    "glb": "assets/environments/suburban_house_environment.glb",
    "scale": 1.0,
    "offset": [0, -0.86, 0],
    "camera": {
      "position": [0, 4.0, 10.5],
      "target": [0, 2.0, -1.4],
      "fovFactor": 2.0
    }
  }
}
```

A shot-level `environment.glb` overrides the episode-level asset. `offset` uses the project's SDF coordinate convention: +X right, +Y up, +Z toward the camera. The default vertical offset aligns the environment ground with the existing Roblox character foot plane.

The suburban house set is a stylized-realistic exterior environment, not a photogrammetric or fully textured photorealistic scene. It is an exterior set; it is not suitable as an interior walkthrough without additional room geometry.
