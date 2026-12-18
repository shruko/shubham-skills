#!/usr/bin/env python3
"""Probe a local video and extract review frames without altering the source."""

import argparse
import json
import math
from pathlib import Path
import subprocess


def probe_video(video):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration:stream=index,codec_type,codec_name,pix_fmt,width,height,"
            "avg_frame_rate,duration:stream_disposition=attached_pic:"
            "stream_side_data=rotation:stream_tags=alpha_mode",
            "-of", "json", str(video),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    metadata = json.loads(result.stdout)
    streams = metadata.get("streams", [])
    picture = next(
        (
            stream for stream in streams
            if stream["codec_type"] == "video"
            and not stream.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    if picture is None:
        raise ValueError("The input has no video stream.")

    duration = None
    for value in (picture.get("duration"), metadata.get("format", {}).get("duration")):
        if value not in (None, "N/A"):
            seconds = float(value)
            if math.isfinite(seconds) and seconds > 0:
                duration = seconds
                break
    return picture, duration, any(stream["codec_type"] == "audio" for stream in streams)


def extract_frame(video, stream_index, seconds, target):
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
            "-ss", f"{seconds:.9f}", "-i", str(video), "-map", f"0:{stream_index}",
            "-frames:v", "1", "-vf", "scale=w=360:h=640:"
            "force_original_aspect_ratio=decrease:reset_sar=1",
            "-update", "1", str(target),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return target.is_file()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path, help="new folder for PNG frames")
    parser.add_argument(
        "--times", type=float, nargs="+", metavar="SECONDS",
        help="source times in seconds (default: first frame, early hook, middle, near end)",
    )
    args = parser.parse_args()
    video = args.video.resolve()
    output = args.output.resolve()
    if not video.is_file():
        parser.error(f"Video file not found: {video}")
    if output.exists():
        parser.error(f"Output folder already exists: {output}")

    skipped = []
    try:
        picture, duration, has_audio = probe_video(video)
        if args.times is None:
            times = [0.0] if duration is None else sorted({
                0.0, min(1.5, duration * 0.25), duration * 0.5, duration * 0.85,
            })
        else:
            times = args.times
        for seconds in times:
            if not math.isfinite(seconds) or seconds < 0:
                raise ValueError("Frame times must be finite, nonnegative seconds.")
            if duration is not None and seconds >= duration:
                raise ValueError(f"{seconds:g}s is outside the {duration:g}s video.")

        output.mkdir()
        frames = []
        for index, seconds in enumerate(times, 1):
            target = output / f"frame-{index:02d}.png"
            if extract_frame(video, picture["index"], seconds, target):
                frames.append({"requested_seconds": seconds, "file": str(target)})
            elif args.times is not None or seconds == 0:
                raise ValueError(f"No frame decoded at {seconds:g}s. Choose an earlier timestamp.")
            else:
                skipped.append(seconds)
    except subprocess.CalledProcessError as error:
        parser.error(error.stderr.strip() or f"{error.cmd[0]} failed.")
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(json.dumps({
        "source": str(video),
        "duration_seconds": duration,
        "video_stream": picture,
        "has_audio": has_audio,
        "frames": frames,
        "skipped_seconds": skipped,
    }, indent=2))


if __name__ == "__main__":
    main()
