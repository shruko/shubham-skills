"""Portable, non-destructive environment and project preparation for video-editing."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

from asset_library import LIBRARY
from studio_paths import assets, config_path, save_settings, whisper_python, workspace
from studio_runtime import DEPENDENCIES, gsap_path, prepare_gsap, verified_gsap

SKILL = Path(__file__).resolve().parents[1]
CONFIG = DEPENDENCIES["hyperframes"]
TEMPLATES = json.loads((SKILL / "hyperframes/templates.json").read_text(encoding="utf-8"))
FOLDERS = ("Inbox", "Projects/Reels", "Projects/YouTube", "Projects/Courses", "Showcase", "Cache", "Archive")
FORMATS = {"reel": "Reels", "youtube": "YouTube", "course": "Courses"}


def release(value=None):
    value = value or CONFIG["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value):
        raise ValueError("Choose an exact stable HyperFrames version, not latest or a range.")
    return value


def upstream(version):
    return workspace() / "Cache" / "hyperframes-upstream" / version


def run(command, cwd=None):
    return subprocess.run(command, cwd=cwd, check=True, capture_output=True, text=True, timeout=180).stdout.strip()


def required_refs(path):
    return [path / "LICENSE", path / "skills/hyperframes/scripts/plugin-cli.mjs",
            *(path / "skills" / name / "SKILL.md" for name in CONFIG["skills"])]


def verify_checkout(path, version):
    if not (path / ".git").exists():
        raise ValueError(f"Unrecognized upstream cache: {path}; preserve it and inspect manually.")
    if run(["git", "remote", "get-url", "origin"], path) != CONFIG["repository"]:
        raise ValueError(f"Unexpected upstream origin: {path}")
    head = run(["git", "rev-parse", "HEAD"], path)
    expected = CONFIG["commit"] if version == CONFIG["version"] else CONFIG["previousReleases"].get(version)
    if expected and head != expected:
        raise ValueError(f"Upstream pinned commit mismatch: {path}")
    if head != run(["git", "rev-parse", f"refs/tags/v{version}^{{commit}}"], path):
        raise ValueError(f"Upstream release mismatch: {path}")
    if run(["git", "status", "--porcelain"], path):
        raise ValueError(f"Upstream checkout has local modifications: {path}")
    missing = [str(p) for p in required_refs(path) if not p.is_file()]
    if missing:
        raise ValueError("Missing required upstream references: " + ", ".join(missing))
    return run(["git", "rev-parse", "HEAD"], path)


def prepare_dirs():
    for name in FOLDERS:
        (workspace() / name).mkdir(parents=True, exist_ok=True)


def fetch_upstream(version):
    target = upstream(version)
    if target.exists():
        return verify_checkout(target, version)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hyperframes-", dir=target.parent) as temp:
        staged = Path(temp) / "checkout"
        run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", "--branch", f"v{version}", "--single-branch",
             CONFIG["repository"], str(staged)])
        run(["git", "sparse-checkout", "set", *(f"skills/{name}" for name in CONFIG["skills"])], staged)
        commit = verify_checkout(staged, version)
        if target.exists():
            return verify_checkout(target, version)
        staged.rename(target)
    return commit


def tool_version(executable, *arguments):
    if executable:
        try:
            return run([str(executable), *arguments]).splitlines()[0]
        except (OSError, subprocess.SubprocessError, IndexError):
            pass
    return None


def desktop_app():
    home = Path.home()
    system = platform.system()
    if system == "Darwin":
        candidates = [Path("/Applications/HyperFrames.app"), home / "Applications/HyperFrames.app"]
    elif system == "Windows":
        bases = [Path(os.environ[name]) for name in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)")
                 if os.environ.get(name)]
        candidates = [base / suffix for base in bases for suffix in
                      ("Programs/HyperFrames/HyperFrames.exe", "HyperFrames/HyperFrames.exe")]
    else:
        candidates = [Path(exe) for name in ("hyperframes-desktop", "HyperFrames") if (exe := shutil.which(name))]
        candidates += list((home / "Applications").glob("HyperFrames*.AppImage"))
    return next((str(path) for path in candidates if path.exists()), None)


def cli_command(version, arguments, allow_download=False):
    cache = upstream(version)
    verify_checkout(cache, version)
    node = shutil.which("node")
    raw = tool_version(node, "--version")
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", raw or "")
    if not match or tuple(map(int, match.groups())) < tuple(map(int, CONFIG["nodeMinimum"].split("."))):
        raise ValueError(f'Install Node.js {CONFIG["nodeMinimum"]} or newer with npm.')
    env = dict(os.environ, HYPERFRAMES_SKIP_SKILLS="1", HYPERFRAMES_NO_UPDATE_CHECK="1",
               HYPERFRAMES_NO_AUTO_INSTALL="1", HYPERFRAMES_STANDALONE_CLI_VERSION=version,
               npm_config_offline="false" if allow_download else "true")
    # The upstream launcher also handles Windows npm invocation and project cwd.
    return [node, str(cache / "skills/hyperframes/scripts/plugin-cli.mjs"), *arguments], env


def probe_cli(version, arguments, allow_download=False):
    command, env = cli_command(version, arguments, allow_download)
    result = subprocess.run(command, env=env, text=True, capture_output=True, timeout=180)
    if result.returncode:
        raise ValueError((result.stderr or result.stdout).strip() or f"HyperFrames exited {result.returncode}.")
    return result.stdout.strip()


def check(version, verify_runtime=False):
    names = ("node", "npm", "npx", "git", "ffmpeg", "ffprobe", "uv", "earshot")
    tools = {name: shutil.which(name) for name in names}
    versions = {name: tool_version(path, "-version" if name in ("ffmpeg", "ffprobe") else "--version")
                for name, path in tools.items()}
    root = workspace()
    existing_parent = next(path for path in (root, *root.parents) if path.exists())
    whisper = whisper_python(SKILL)
    whisper_version = tool_version(whisper if whisper.is_file() else None, "-c",
                                   "from importlib.metadata import version; print(version('whisperx'))")
    models = Path(os.environ.get("HF_HUB_CACHE") or Path(os.environ.get("HF_HOME") or
                  Path.home() / ".cache/huggingface") / "hub")
    reference_error = None
    revision = None
    try:
        revision = verify_checkout(upstream(version), version)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        reference_error = str(error)
    runtime = None
    runtime_error = None
    if verify_runtime:
        try:
            runtime = probe_cli(version, ["--version"])
            if runtime.removeprefix("v") != version:
                raise ValueError(f"Expected HyperFrames {version}; launcher returned {runtime!r}.")
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            runtime_error = str(error)
    return {"platform": platform.platform(), "architecture": platform.machine(), "cpu_count": os.cpu_count(),
            "python": sys.executable, "python_version": platform.python_version(),
            "python_compatible": sys.version_info >= (3, 12), "tools": tools, "versions": versions,
            "workspace": str(root), "config": str(config_path()), "free_bytes": shutil.disk_usage(existing_parent).free,
            "assets": str(assets()), "fonts_available": [item["file"] for item in LIBRARY["fonts"]
                                                          if (assets() / "fonts" / item["file"]).is_file()],
            "asset_folders": [name for name in LIBRARY["folders"] if (assets() / name).is_dir()],
            "whisperx_python": str(whisper), "whisperx_version": whisper_version,
            "model_cache": str(models), "cached_model_candidates": sorted(p.name for p in models.glob("models--*")),
            "hyperframes_version": version, "upstream_path": str(upstream(version)),
            "upstream_commit": revision, "upstream_error": reference_error,
            "animation_asset_verified": verified_gsap(gsap_path()), "cli_version": runtime, "cli_error": runtime_error, "desktop_candidate": desktop_app(),
            "renderer_check": "Run managed CLI doctor and browser path, then render a smoke test."}


def prepare_whisperx():
    executable = whisper_python(SKILL)
    if executable.is_file():
        if tool_version(executable, "-c", "from importlib.metadata import version; print(version('whisperx'))") == "3.8.6":
            return
        if executable != workspace() / "Cache/whisperx/.venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python"):
            raise ValueError(f"The configured WhisperX environment is incompatible: {executable}")
    uv = shutil.which("uv")
    if not uv:
        raise ValueError("Install uv to prepare WhisperX.")
    destination = workspace() / "Cache/whisperx"
    destination.mkdir(parents=True, exist_ok=True)
    # The existing lock resolves the tested Apple Silicon environment only.
    mac_arm = platform.system() == "Darwin" and platform.machine() == "arm64"
    manifest = (SKILL / "whisperx/pyproject.toml").read_text(encoding="utf-8")
    if mac_arm:
        shutil.copyfile(SKILL / "whisperx/uv.lock", destination / "uv.lock")
    else:
        manifest = manifest.split("environments =", 1)[0]
    (destination / "pyproject.toml").write_text(manifest, encoding="utf-8")
    subprocess.run([uv, "sync", "--python", "3.12", *(["--locked"] if mac_arm else [])], cwd=destination, check=True)


def prepare_earshot():
    if tool_version(shutil.which("earshot"), "--version"):
        return
    uv = shutil.which("uv")
    if not uv:
        raise ValueError("Install uv to prepare Earshot.")
    pin = DEPENDENCIES["earshot"]
    requirement = f'earshot @ git+{pin["repository"]}@{pin["commit"]}'
    subprocess.run([uv, "tool", "install", requirement], check=True)


def new_project(kind, slug, version, template=None):
    slug = slug.lower().strip()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or len(slug) > 100:
        raise ValueError("Use a short lowercase hyphen-separated project slug.")
    preset = TEMPLATES.get(template)
    if template and (not preset or preset["format"] != kind):
        raise ValueError(f"Template {template} does not match {kind}.")
    prepare_dirs()
    parent = workspace() / "Projects" / FORMATS[kind]
    base = f"{dt.date.today().isoformat()}-{slug}"
    suffix = 1
    while True:
        target = parent / (base if suffix == 1 else f"{base}-{suffix}")
        try:
            target.mkdir()
            break
        except FileExistsError:
            suffix += 1
    for name in ("footage", "planning", "transcripts", "exports", "publishing"):
        (target / name).mkdir()
    (target / "planning" / "studio-project.json").write_text(
        json.dumps({"schemaVersion": 1, "format": kind, "hyperframesVersion": version,
                    "hyperframesDirectory": "hyperframes",
                    **({"template": template, "startingSettings": preset} if preset else {})}, indent=2) + "\n", encoding="utf-8")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    check_args = sub.add_parser("check")
    check_args.add_argument("--runtime", action="store_true", help="Verify the existing exact CLI offline.")
    prepare = sub.add_parser("prepare")
    prepare.add_argument("--fetch-upstream", action="store_true", help="Allow an upstream Git download.")
    prepare.add_argument("--runtime", action="store_true", help="Allow the exact CLI package download if needed.")
    prepare.add_argument("--whisperx", action="store_true", help="Allow compatible WhisperX dependency installation.")
    prepare.add_argument("--earshot", action="store_true", help="Allow the pinned optional Earshot installation.")
    config = sub.add_parser("configure")
    config.add_argument("--workspace", type=Path)
    config.add_argument("--assets", type=Path)
    config.add_argument("--whisperx", type=Path)
    new = sub.add_parser("new")
    new.add_argument("--format", choices=FORMATS, required=True)
    new.add_argument("--slug", required=True)
    new.add_argument("--template", choices=TEMPLATES)
    cli = sub.add_parser("cli", help="Run the managed upstream launcher offline by default.")
    cli.add_argument("arguments", nargs=argparse.REMAINDER)
    for command in (check_args, prepare, new, cli):
        command.add_argument("--version", help="Exact approved HyperFrames release.")
    args = parser.parse_args()
    try:
        selected = getattr(args, "version", None)
        if not selected and args.action == "cli":
            for current in (Path.cwd(), Path.cwd().parent):
                metadata = current / "planning/studio-project.json"
                if metadata.is_file():
                    recorded = json.loads(metadata.read_text(encoding="utf-8"))["hyperframesVersion"]
                    if recorded not in {CONFIG["version"], *CONFIG["previousReleases"]}:
                        raise ValueError(f"Project records HyperFrames {recorded}. Approve the exact runtime before use.")
                    selected = recorded
                    break
        version = release(selected)
        if args.action == "cli":
            arguments = args.arguments[1:] if args.arguments[:1] == ["--"] else args.arguments
            if not arguments or arguments[0] in {"skills", "update", "upgrade", "--script"} or any(
                    a == "--cli-version" or a.startswith("--cli-version=") for a in arguments):
                raise ValueError("Specify a project command after --. Manage upgrades through the dependency manifest.")
            command, env = cli_command(version, arguments)
            return subprocess.call(command, env=env)
        if args.action == "configure":
            path = save_settings(workspace=args.workspace or workspace(), assets=args.assets, whisperx=args.whisperx)
            prepare_dirs()
            result = {"config": str(path), "workspace": str(workspace()), "assets": str(assets())}
        elif args.action == "check":
            result = check(version, args.runtime)
        elif args.action == "prepare":
            prepare_dirs()
            if not os.environ.get("CONTENT_STUDIO_ROOT") and not config_path().exists():
                save_settings(workspace=workspace())
            if args.fetch_upstream or args.runtime:
                fetch_upstream(version)
            if args.runtime:
                try:
                    actual = probe_cli(version, ["--version"])
                except ValueError:
                    actual = probe_cli(version, ["--version"], allow_download=True)
                if actual.removeprefix("v") != version:
                    raise ValueError(f"Unexpected launcher version: {actual}")
                prepare_gsap()
            if args.whisperx:
                prepare_whisperx()
            if args.earshot:
                prepare_earshot()
            result = check(version, args.runtime)
        else:
            result = {"project": str(new_project(args.format, args.slug, version, args.template)), "hyperframes_version": version}
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(getattr(error, "stderr", None) or str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
