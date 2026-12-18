"""Install each skill independently with the official Skills CLI in disposable projects."""
import subprocess
import tempfile
import zipfile
from pathlib import Path

from package_plugins import package

AGENTS = ["codex", "claude-code", "antigravity", "antigravity-cli", "opencode", "amp"]


def main():
    with tempfile.TemporaryDirectory(prefix="skills-cli-test-") as directory:
        root = Path(directory)
        archive = package("chatgpt", root / "source.zip")
        source = root / "source"
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(source)
        for skill in sorted((source / "skills").iterdir()):
            project = root / ("project-" + skill.name)
            project.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=project, check=True)
            args = ["npx", "--yes", "skills@1.11.0", "add", str(source),
                    "--skill", skill.name, "-a", *AGENTS, "--copy", "-y"]
            result = subprocess.run(args, cwd=project, text=True, capture_output=True)
            if result.returncode:
                raise RuntimeError(f"{skill.name}: {result.stderr[-2000:]}")
            installed = list(project.rglob("SKILL.md"))
            if not installed or any(path.parent.name != skill.name for path in installed):
                raise RuntimeError(f"Independent install failed for {skill.name}")
            expected = (skill / "SKILL.md").read_bytes()
            if any(path.read_bytes() != expected for path in installed):
                raise RuntimeError(f"Skill content mismatch for {skill.name}")
            print(f"{skill.name}: {len(installed)} installed copies", flush=True)


if __name__ == "__main__":
    main()
