"""Pin the project animation asset without installing project-local packages."""

import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from studio_paths import workspace


DEPENDENCIES = json.loads((Path(__file__).resolve().parents[1] / "dependencies.json").read_text(encoding="utf-8"))
GSAP = DEPENDENCIES["gsap"]


def gsap_path():
    return workspace() / "Cache" / f'gsap-{GSAP["version"]}.min.js'


def verified_gsap(path):
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == GSAP["sha256"]


def prepare_gsap():
    path = gsap_path()
    if verified_gsap(path):
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(GSAP["url"], timeout=45) as response:
        payload = response.read(1024 * 1024)
    if hashlib.sha256(payload).hexdigest() != GSAP["sha256"]:
        raise ValueError("The project animation dependency did not match its pinned checksum.")
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        staged = Path(file.name)
        file.write(payload)
    try:
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)
    return path
