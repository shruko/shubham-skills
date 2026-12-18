#!/usr/bin/env python3
"""Compile, review, and verify a local edit-plan.json."""

import argparse
from pathlib import Path
from subprocess import CalledProcessError

from edit_alignment import import_alignment, suggest, transcribe
from edit_hyperframes import write_project
from edit_media import assemble, report_delivery
from edit_plan import compile_plan, read_json, require, write_json
from edit_review import make_review, native_files, storyboard
from edit_reconcile import reconcile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("compile", "hyperframes", "rough", "review", "verify"):
        route = commands.add_parser(command)
        route.add_argument("plan", type=Path)
        if command == "verify":
            route.add_argument("video", type=Path)
            route.add_argument("--dialogue", type=Path)
            route.add_argument("--transcript", type=Path)
        route.add_argument("output", type=Path)
        route.add_argument("--opening")
        if command == "review":
            route.add_argument("--draft", type=Path)
            route.add_argument("--suggestions", type=Path)
            route.add_argument("--opening-previews", action="store_true")
            route.add_argument("--source-proxies", action="store_true")
    route = commands.add_parser("import-whisperx")
    route.add_argument("media", type=Path)
    route.add_argument("raw", type=Path)
    route.add_argument("output", type=Path)
    route.add_argument("--offset", type=float, default=0)
    route.add_argument("--method", default="WhisperX 3.8.6")
    route = commands.add_parser("transcribe")
    route.add_argument("media", type=Path)
    route.add_argument("output", type=Path)
    route.add_argument("--language")
    route.add_argument("--model", default="large-v3")
    route.add_argument("--offset", type=float, default=0)
    route.add_argument("--duration", type=float)
    route.add_argument("--threads", type=int, default=4)
    route.add_argument("--chunk-size", type=int, default=15)
    route.add_argument("--offline", action="store_true")
    route = commands.add_parser("suggest")
    route.add_argument("media", type=Path)
    route.add_argument("alignment", type=Path)
    route.add_argument("output", type=Path)
    route.add_argument("--source", required=True)
    route.add_argument("--silence", type=float, default=.55)
    route.add_argument("--pad", type=float, default=.15)
    route.add_argument("--noise", type=float, default=-37)
    route = commands.add_parser("reconcile", help="Project saved timeline changes onto source clocks without editing files.")
    route.add_argument("project", type=Path)
    route.add_argument("plan", type=Path)
    route.add_argument("timeline", type=Path, help="Fresh managed CLI timeline --json output after catch-up.")
    route.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        require(not args.output.exists(), "Choose a new output path.")
        if args.command == "reconcile":
            output = args.output.resolve()
            require(not output.is_relative_to(args.project.resolve()), "Keep reconciliation notes under planning/.")
            write_json(output, reconcile(args.project, read_json(args.plan), read_json(args.timeline)))
            return
        if args.command == "import-whisperx":
            write_json(args.output, import_alignment(args.media, read_json(args.raw), args.method, args.offset))
            return
        if args.command == "transcribe":
            require(args.threads >= 1, "Transcription needs at least one thread.")
            require(5 <= args.chunk_size <= 30, "Choose a chunk size from 5 to 30 seconds.")
            write_json(args.output, transcribe(args.media.resolve(), language=args.language, model=args.model,
                                             offset=args.offset, duration=args.duration,
                                             offline=args.offline, threads=args.threads, chunk_size=args.chunk_size))
            return
        if args.command == "suggest":
            write_json(args.output, suggest(args.media, read_json(args.alignment), args.source,
                                            silence=args.silence, pad=args.pad, noise=args.noise))
            return
        plan = compile_plan(args.plan.resolve(), args.opening)
        if args.command == "compile":
            args.output.mkdir(parents=True, exist_ok=False)
            write_json(args.output / "compiled.json", plan)
            storyboard(plan, args.output)
            native_files(plan, args.output)
        elif args.command == "hyperframes":
            write_project(plan, args.output)
            print(args.output.resolve())
        elif args.command == "rough":
            args.output.parent.mkdir(parents=True, exist_ok=True)
            assemble(plan, args.output.resolve())
        elif args.command == "review":
            if args.draft:
                require(args.draft.is_file(), f"Missing draft: {args.draft}")
            make_review(plan, args.output.resolve(), args.draft.resolve() if args.draft else None,
                        read_json(args.suggestions) if args.suggestions else None, args.opening_previews,
                        args.source_proxies)
        else:
            report_delivery(plan, args.video, args.output, args.dialogue, args.transcript)
        for issue in plan["issues"]:
            print(f"{issue['id']} — {issue['message']}")
    except CalledProcessError as error:
        parser.error((error.stderr or "").strip() or str(error))
    except (OSError, ValueError, AttributeError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
