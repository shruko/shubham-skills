"""Resolve machine-local workspace, cache and shared asset configuration."""

import ctypes
import json
import os
from pathlib import Path
import platform
import re
from tempfile import NamedTemporaryFile
import uuid


def windows_desktop():
    # FOLDERID_Desktop follows Windows Known Folder Move, including OneDrive.
    folder = (ctypes.c_ubyte * 16).from_buffer_copy(uuid.UUID("B4BFCC3A-DB2C-424C-B029-7FE99A87C641").bytes_le)
    pointer = ctypes.c_void_p()
    try:
        result = ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(folder), 0, None, ctypes.byref(pointer))
        return Path(ctypes.wstring_at(pointer)) if result == 0 and pointer.value else None
    finally:
        if pointer.value:
            ctypes.windll.ole32.CoTaskMemFree(pointer)


def desktop(home, system):
    if system == "Windows":
        return windows_desktop()
    if system == "Linux":
        config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "user-dirs.dirs"
        if config.is_file():
            for line in config.read_text(encoding="utf-8").splitlines():
                match = re.fullmatch(r'\s*XDG_DESKTOP_DIR\s*=\s*"([^"\n]*)"\s*', line)
                if match:
                    raw = re.sub(r"^\$(?:HOME\b|\{HOME\})", lambda _: str(home), match[1])
                    path = Path(raw)
                    return path if path.is_absolute() else None
    return home / "Desktop"


def config_path():
    home = Path.home()
    system = platform.system()
    if system == "Darwin":
        base = home / "Library/Application Support"
    elif system == "Windows":
        base = Path(os.environ.get("LOCALAPPDATA") or home / "AppData/Local")
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    return base / "Content Studio" / "video-editing.json"


def settings():
    path = config_path()
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def workspace():
    configured = os.environ.get("CONTENT_STUDIO_ROOT") or settings().get("workspace")
    if configured:
        return Path(configured).expanduser().resolve()
    home = Path.home()
    known = desktop(home, platform.system())
    return ((known if known and known.is_dir() else home) / "Editing").resolve()


def assets():
    configured = os.environ.get("CONTENT_STUDIO_ASSETS") or settings().get("assets")
    return Path(configured or Path.home() / "Content Studio Assets").expanduser().resolve()


def save_settings(**updates):
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {**settings(), **{key: str(Path(value).expanduser().resolve()) for key, value in updates.items() if value}}
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
        staged = Path(file.name)
        json.dump(data, file, indent=2)
        file.write("\n")
    try:
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)
    return path


def whisper_python(skill):
    configured = os.environ.get("CONTENT_STUDIO_WHISPERX") or settings().get("whisperx")
    default = workspace() / "Cache/whisperx/.venv"
    executable = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    if configured:
        path = Path(configured).expanduser()
        return path / executable if path.is_dir() else path
    previous = skill / "whisperx/.venv" / executable
    return previous if previous.is_file() else default / executable
