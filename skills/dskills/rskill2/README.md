# rskill2 asset library

This folder contains the checked-in Snx-style skill source and the local
download area used by the [`snx-rskill2` pipeline](../../../pipelines/snx-rskill2/README.md).
It currently includes the three skill folders, their source ZIP, the bundled
DM Sans font and its OFL text, and no redistributable HDRI, rig, model, or
animation pack.

Runtime assets are intentionally not assumed to be legal to mirror. Put locally
downloaded assets anywhere below this folder, then use the pipeline audit so
discovery and licensing are checked before a render:

```powershell
python pipelines\snx-rskill2\pipeline.py audit-assets
python pipelines\snx-rskill2\pipeline.py prepare-assets
python pipelines\snx-rskill2\pipeline.py init
python pipelines\snx-rskill2\pipeline.py check
```

The audit writes `pipelines\snx-rskill2\workspace\asset_catalog.json`. Add
`--strict` to fail on an invalid or unsupported file, an unknown license, or a
file of at least 50 MiB. `--assets-dir` selects a download folder other than
this one.
Generated `_snx_extracted` animation folders are ignored by Git and are
included in later audits after extraction.

## Supported runtime formats

| Kind | Formats and expected names | Pipeline consumer |
|---|---|---|
| Character rig | `Starter_Blocky_Rig.blend` | `bd.py` character loader |
| Faces | PNG/JPEG/TGA files in a `Roblox HD Faces` folder | cast face swaps |
| Character animation | Quaternius `UAL1_Standard.glb`, `UAL2_Standard.glb`; KayKit `Rig_Medium_*.glb`; Mixamo FBX; CMU BVH | `mod_mocap.py` |
| Props and models | GLB, glTF, FBX, OBJ, Blender | `bd.py` prop importer |
| Lighting | HDR, EXR | `bd.py` HDRI/world loader |
| Material/detail images | PNG, JPEG, TGA, named ambientCG colour/normal/roughness maps | `bd.py` texture loader |
| Captions | TTF font | `captions.py`; bundled DM Sans is the default |
| Narration/audio | WAV, MP3, M4A, OGG, FLAC, AAC | FFmpeg assembly |

Archives are not runtime formats. `prepare-assets` safely extracts only the
three known Quaternius/KayKit animation ZIP names into `_snx_extracted`.
Other ZIPs must be inspected and extracted intentionally; the audit reports
them as `not_directly_consumable`.

## Wiring assets into stories

`init` writes an isolated `snx_config.json`. The skill recursively discovers
well-known rig, face, animation, texture, and HDRI files by name below
`assets_dir`. For nonstandard models, set an explicit prop slot:

```json
{
  "props": {
    "house_a": "models/suburban_house.glb",
    "house_b": "models/second_house.glb",
    "pines": "models/pine_cluster.glb",
    "cars": "models/car_pack.glb"
  }
}
```

Supported slots are `house_a`, `house_b`, `pines`, `oaks`, `fence`, `mailbox`,
`cars`, and `street_lamp`. A scene can also pass a supported model path
directly to `bd.import_glb`. Missing optional assets use visible stand-ins and
print `SNX MISSING`; the required rig and HD faces must exist before a scene
can be built as designed.

For varied stories, pass a different original scene script with
`pipeline.py build --scene ...` or `generate --scene ...`. The library
provides reusable visual components and motion, not unique scripts: every
publishable episode still needs a distinct premise, storyboard, narration,
human review, and asset-license record.

## GitHub redistribution

- Do not commit the Roblox Starter Rig/HD Faces unless the source terms are
  verified to permit redistribution; the bundled skill explicitly says not
  to redistribute them.
- Record the source, creator, license, commercial/modification permissions,
  attribution, and evidence for every runtime download in
  `pipelines/snx-rskill2/compliance/asset_licensing_register.json`.
- Prefer Git LFS for legitimate-to-share binary assets at or above 50 MiB,
  after the source license permits redistribution. GitHub blocks files over
  100 MiB, and normal Git is a poor fit for repeated large binary changes.
- The checked-in 225 KiB skill ZIP duplicates the extracted source. It is
  small enough for normal Git but requires a provenance note for future
  updates.
- `New Text Document.txt` is only a link to an external Google Drive folder.
  It does not provide a file inventory, checksum, source licence, or
  redistribution permission, so the link is not license evidence.
- Generated workspaces, Python environments, caches, rendered frames, and
  `_snx_extracted` output must not be pushed.

The audit's `license_blocker`, `large_file_blocker`, and `push_blockers` fields
are mechanical checks, not legal approval. Unknown provenance remains a
publishing blocker even when the file format is valid.
