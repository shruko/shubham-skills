"""Locate reusable media in the per-user Content Studio asset library."""

import json
from pathlib import Path, PurePosixPath

from studio_paths import assets


LIBRARY = json.loads((Path(__file__).resolve().parents[1] / "asset-library.json").read_text(encoding="utf-8"))


def library_root():
    return assets()


def library_asset(name):
    relative = PurePosixPath(name)
    if (len(relative.parts) < 2 or relative.parts[0] not in LIBRARY["folders"]
            or ".." in relative.parts or ":" in name or "\\" in name):
        raise ValueError(f"Use a library path such as library:sfx/click.flac. Received {name!r}.")
    path = library_root() / relative
    if not path.is_file():
        raise ValueError(f"Missing library asset: {path}. Run setup_assets.py for stock fonts and sounds.")
    return path.resolve()


def former_sound_path(path):
    """Map retired stock sounds so existing editable plans can still compile."""
    original = path.as_posix().replace("\\", "/")
    old_directory, _, name = original.rpartition("/assets/edit-sfx/")
    old_paths = ("skills/content-studio/references/video-editing",
                 "skills/shubham-content/references/video-editing")
    if old_directory.endswith(old_paths) and name in LIBRARY["sounds"]["cues"]:
        return library_asset(f"sfx/{name}")
    return path
