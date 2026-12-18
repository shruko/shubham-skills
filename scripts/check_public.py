#!/usr/bin/env python3
"""Scan tracked data without displaying matched values."""
import argparse
import re
import subprocess
from pathlib import PurePosixPath

PATTERNS = {
    "private key": rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----",
    "AWS key": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "Google API key": rb"\bAIza[A-Za-z0-9_-]{35}\b",
    "GitHub token": rb"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b",
    "API token": rb"\b(?:sk-(?:proj-|ant-api03-)?[A-Za-z0-9_-]{24,}|xox[baprs]-[A-Za-z0-9-]{20,})\b",
    "private workspace URL": rb"https?://(?:docs\.google\.com/(?:spreadsheets|document|presentation)/d/|drive\.google\.com/drive/(?:u/\d+/)?folders/)[A-Za-z0-9_-]{15,}",
    "personal email": rb"\b[A-Za-z0-9._%+-]+@(?:gmail\.com|outlook\.com|yahoo\.com|hotmail\.com)\b",
    "user home path": rb"/Users/[A-Za-z0-9_.-]+/",
    "URL credentials": rb"https?://[^\s/:@]+:[^\s/@]+@",
    "literal credential": rb"(?im)\b(?:api[_-]?key|password|client[_-]?secret|access[_-]?token|secret[_-]?key)\s*[:=]\s*[\"'][^\s\"'<>]{12,}[\"']",
}

PRIVATE_EXTENSIONS = {".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3", ".db", ".kdbx", ".srt", ".vtt", ".xlsx"}


def git(*args):
    return subprocess.check_output(["git", *args])


def file_rule(path):
    name = PurePosixPath(path).name.lower()
    if name == ".env" or name.startswith(".env.") or PurePosixPath(path).suffix.lower() in PRIVATE_EXTENSIONS:
        return "private file type"
    if path.startswith(("work/", "private/", "content/analytics/")) or path == "content/backlog.csv":
        return "private data location"
    if path.startswith("content/projects/") and not (path.startswith("content/projects/templates/") or path == "content/projects/README.md"):
        return "private project record"
    if path.startswith("content/research/") and path != "content/research/TEMPLATE.md":
        return "private research record"
    return None


def findings(path, data):
    result = []
    rule = file_rule(path)
    if rule:
        result.append(rule)
    for name, pattern in PATTERNS.items():
        if re.search(pattern, data):
            result.append(name)
    return result


def scan_index():
    failures = 0
    for record in git("ls-files", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        path = raw_path.decode("utf-8", errors="replace")
        oid = metadata.split()[1].decode()
        for rule in findings(path, git("cat-file", "blob", oid)):
            print(f"{path}: {rule}")
            failures += 1
    return failures


def scan_commit(ref):
    failures = 0
    for record in git("ls-tree", "-r", "-z", ref).split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        if metadata.split()[1] != b"blob":
            continue
        path = raw_path.decode("utf-8", errors="replace")
        for rule in findings(path, git("cat-file", "blob", metadata.split()[2].decode())):
            print(f"{path}: {rule}")
            failures += 1
    for name, pattern in PATTERNS.items():
        if re.search(pattern, git("show", "-s", "--format=%an%n%ae%n%cn%n%ce%n%B", ref)):
            print(f"Commit metadata: {name}")
            failures += 1
    return failures


def scan_history():
    failures = 0
    records = git("rev-list", "--objects", "--all").splitlines()
    for record in records:
        oid, _, raw_path = record.partition(b" ")
        if not raw_path:
            continue
        if git("cat-file", "-t", oid.decode()).strip() != b"blob":
            continue
        path = raw_path.decode("utf-8", errors="replace")
        for rule in findings(path, git("cat-file", "blob", oid.decode())):
            print(f"{oid.decode()[:12]} {path}: {rule}")
            failures += 1
    return failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", help="Scan reachable Git history")
    parser.add_argument("--ref", help="Scan a committed tree and its metadata")
    args = parser.parse_args()
    count = scan_history() if args.history else scan_commit(args.ref) if args.ref else scan_index()
    print(f"Public-data scan: {count} findings")
    raise SystemExit(bool(count))
