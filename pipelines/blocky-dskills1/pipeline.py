"""Independent dskills1 studio powered by the shared blocky pipeline."""

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipelines.blocky.pipeline import main


if __name__ == "__main__":
    main(
        source=ROOT / "skills" / "dskills" / "dskills1" / "Roblox Animation Skills or Plugin" / "blocky-3d-story-video",
        workspace=ROOT / "pipelines" / "blocky-dskills1" / "workspace",
    )
