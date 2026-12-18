"""Download the font and sound presets into the machine-local asset library."""

import argparse
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
from subprocess import CalledProcessError, run
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile, is_zipfile

from asset_library import LIBRARY, library_root


def download(url):
    request = Request(url, headers={"User-Agent": "Content-Studio-Assets/1.0"})
    with urlopen(request, timeout=20) as stream:
        return stream.read()


def verify(data, expected, description):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch for {description}.")


def read_sound_pack(local):
    if local:
        return local.read_bytes()
    for url in LIBRARY["sounds"]["downloads"]:
        try:
            data = download(url)
        except URLError:
            continue
        if is_zipfile(BytesIO(data)):
            return data
    raise ValueError(f"Download Interface Sounds from {LIBRARY['sounds']['page']} and pass --sound-pack ZIP.")


def build_sounds(names, pack_data, stage):
    config = LIBRARY["sounds"]
    stage.mkdir()
    with ZipFile(BytesIO(pack_data)) as pack:
        for member in {item for name in names for item in config["cues"][name]}:
            data = pack.read(member)
            verify(data, config["sources"][member], member)
            (stage / Path(member).name).write_bytes(data)
    for name in names:
        inputs = config["cues"][name]
        command = ["ffmpeg", "-v", "error", "-nostdin"]
        for source in inputs:
            command.extend(["-i", str(stage / Path(source).name)])
        if len(inputs) > 1:
            delays = config["typingDelaysMs"]
            filters = [f"[{i}:a]adelay={delay}:all=1[a{i}]" for i, delay in enumerate(delays)]
            mix = "".join(f"[a{i}]" for i in range(len(inputs)))
            filters.append(f"{mix}amix=inputs={len(inputs)}:normalize=0")
            command.extend(["-filter_complex", ";".join(filters)])
        run([*command, "-ar", "48000", "-c:a", "flac", str(stage / name)], check=True)


def setup(root, *, sound_pack=None, check=False):
    fonts = [(Path("fonts", item["file"]), item["url"], item["sha256"]) for item in LIBRARY["fonts"]]
    licenses = [(Path("fonts", name), url, None) for name, url in LIBRARY["licenses"].items()]
    missing_fonts = []
    for path, url, checksum in fonts + licenses:
        if not (root / path).is_file():
            missing_fonts.append((path, url, checksum))
        elif checksum:
            verify((root / path).read_bytes(), checksum, str(root / path))
    missing_sounds = [name for name in LIBRARY["sounds"]["cues"] if not (root / "sfx" / name).is_file()]
    missing = [path for path, _, _ in missing_fonts] + [Path("sfx", name) for name in missing_sounds]
    if check:
        for path in missing:
            print(f"Missing: {root / path}")
        return not missing

    for folder in LIBRARY["folders"]:
        (root / folder).mkdir(parents=True, exist_ok=True)
    if not missing:
        return True

    with TemporaryDirectory(prefix=".asset-setup-", dir=root) as directory:
        stage = Path(directory)
        for path, url, checksum in missing_fonts:
            data = download(url)
            if checksum:
                verify(data, checksum, url)
            (stage / path).parent.mkdir(parents=True, exist_ok=True)
            (stage / path).write_bytes(data)
        if missing_sounds:
            build_sounds(missing_sounds, read_sound_pack(sound_pack), stage / "sfx")
        for path in missing:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(stage / path, target)
            except FileExistsError:
                pass
    return True


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Check local files without downloading.")
    cli.add_argument("--sound-pack", type=Path, help="Use a downloaded Kenney Interface Sounds ZIP.")
    args = cli.parse_args()
    root = library_root()
    print(f"Content Studio asset library: {root}")
    try:
        if not setup(root, sound_pack=args.sound_pack, check=args.check):
            cli.exit(1, "Run setup_assets.py to install the missing assets.\n")
    except (OSError, KeyError, ValueError, BadZipFile, CalledProcessError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
