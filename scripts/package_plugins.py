"""Package both providers from the same Git index, excluding local files."""
import argparse
import subprocess
import zipfile
from pathlib import Path

from check_public import findings

ROOT = Path(__file__).resolve().parents[1]


def package(provider, destination):
    manifest = "plugin.json" if provider == "chatgpt" else "integrations/antigravity/plugin.json"
    files = subprocess.check_output(["git", "ls-files", "-z", "skills"], cwd=ROOT).split(b"\0")
    names = [name.decode() for name in files if name]
    entries = [(manifest, "plugin.json"), ("LICENSE", "LICENSE"),
               ("THIRD_PARTY_NOTICES.md", "THIRD_PARTY_NOTICES.md")]
    entries.extend((name, name) for name in names)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for source, name in entries:
            data = subprocess.check_output(["git", "show", ":" + source], cwd=ROOT)
            if findings(source, data):
                raise ValueError(f"Public-data check failed for {source}")
            archive.writestr(name, data)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=("chatgpt", "antigravity"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(package(args.provider, args.output))
