# dskills1 blocky story studio

The downloaded `skills/dskills/dskills1/Roblox Animation Skills or Plugin/blocky-3d-story-video`
contains the **same skill archive** as the `dskills2` blocky story package.
This launcher reuses the tested [blocky pipeline](../blocky/README.md) but
extracts this copy into its **own** `pipelines/blocky-dskills1/workspace/studio`.
Node modules, Python environment, projects, sound effects, previews and
exports stay separate from the `dskills2`, 2D Vintage, and root Roblox pipelines.
The workspace is gitignored.

From the repository root on Windows:

```powershell
python pipelines\blocky-dskills1\pipeline.py sample
python pipelines\blocky-dskills1\pipeline.py new my-story
python pipelines\blocky-dskills1\pipeline.py storyboard my-story
python pipelines\blocky-dskills1\pipeline.py render my-story --frames 60
python pipelines\blocky-dskills1\pipeline.py render my-story
```

The sample renders a two-second MP4 with a **robotic test voice** to
`pipelines/blocky-dskills1/workspace/studio/out/example_preview.mp4`.
For an original story, follow the [full workflow](../blocky/README.md),
substituting `pipelines\blocky-dskills1\pipeline.py` for its commands and
using this studio folder for alignment and audio mixing. Approve the script,
voice, cast, and storyboard before rendering the final MP4.
