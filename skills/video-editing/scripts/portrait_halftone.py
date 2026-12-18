#!/usr/bin/env python3
"""Render a shot-matched colored portrait halftone for Dot Reveal."""

import argparse
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from inspect_reel import probe_video


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="An isolated source clip")
    parser.add_argument("output", type=Path, help="The new halftone MP4")
    parser.add_argument("--cell", type=int, default=15, help="Dot spacing in pixels")
    args = parser.parse_args()
    if args.cell < 5:
        parser.error("--cell must be at least 5 pixels.")
    if args.output.exists() or args.input.resolve() == args.output.resolve():
        parser.error("Choose a new output path.")

    video, _, _ = probe_video(args.input)
    width, height = video["width"], video["height"]
    fps = video.get("avg_frame_rate") or "30"
    columns, rows = math.ceil(width / args.cell), math.ceil(height / args.cell)
    decoder = ["ffmpeg", "-v", "error", "-i", str(args.input), "-vf", f"scale={columns}:{rows}:flags=area",
               "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    encoder = ["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{width}x{height}", "-r", fps, "-i", "-", "-c:v", "libx264",
               "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", str(args.output)]
    sample_size = columns * rows * 3
    with subprocess.Popen(decoder, stdout=subprocess.PIPE) as source:
        with subprocess.Popen(encoder, stdin=subprocess.PIPE) as output:
            while samples := source.stdout.read(sample_size):
                if len(samples) != sample_size:
                    raise RuntimeError("The decoder returned a partial frame.")
                pixels = Image.frombytes("RGB", (columns, rows), samples)
                frame = Image.new("RGB", (width, height), "#111015")
                draw = ImageDraw.Draw(frame)
                for index, (red, green, blue) in enumerate(pixels.getdata()):
                    luminance = (0.21 * red + 0.72 * green + 0.07 * blue) / 255
                    radius = args.cell * (0.12 + 0.49 * luminance)
                    x = (index % columns + 0.5) * args.cell
                    y = (index // columns + 0.5) * args.cell
                    color = (min(255, red + 22), min(255, green + 10), blue)
                    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)
                output.stdin.write(frame.tobytes())
            output.stdin.close()
            if output.wait() or source.wait():
                raise SystemExit("FFmpeg could not finish the halftone render.")


if __name__ == "__main__":
    main()
