"""Make frame-accurate drafts and inspect encoded delivery media."""

from array import array
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from edit_plan import read_json, require, write_json


def ffmpeg(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *args],
                          capture_output=True, text=True, check=True).stderr


def fit_filter(canvas, fit):
    width, height = canvas["width"], canvas["height"]
    fit_style = "increase" if fit == "cover" else "decrease"
    resize = (f"scale={width}:{height}:force_original_aspect_ratio={fit_style}:"
              "force_divisible_by=2:reset_sar=1")
    final = f"crop={width}:{height}" if fit == "cover" else f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:0x111111"
    return f"{resize},{final},setsar=1"


def assemble(plan, output, cuts=None):
    """Normalize each segment before concatenating, including silent source tracks."""
    require(not output.exists() and output.suffix == ".mp4", "Choose a new .mp4 path.")
    canvas = plan["canvas"]
    fps = canvas["fps"]
    cuts = plan["cuts"] if cuts is None else cuts
    with TemporaryDirectory(prefix=".assembly-", dir=output.parent) as directory:
        stage = Path(directory)
        entries = []
        for index, cut in enumerate(cuts):
            source = plan["sources"][cut["source"]]
            start, end = cut["start"] / fps, cut["end"] / fps
            frames = cut["end"] - cut["start"]
            video = (f"fps={fps}:start_time=0,trim=start_frame={cut['start']}:end_frame={cut['end']},"
                     f"setpts=PTS-STARTPTS,{fit_filter(canvas, source['fit'])}")
            args = ["-loglevel", "error", "-i", source["path"]]
            if source["audio"]:
                audio_input = "0:a:0"
            else:
                args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
                audio_input = "1:a:0"
                start, end = 0, frames / fps
            # Use PCM in the intermediate so each join has no AAC encoder delay.
            audio = (f"aresample=48000:async=1:first_pts=0,atrim=start={start:.12f}:end={end:.12f},"
                     f"asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"apad,atrim=duration={frames/fps:.12f},volume={source['gainDb']}dB")
            name = f"part-{index:04d}.mov"
            ffmpeg([*args, "-map", f"0:{source['stream']}", "-map", audio_input,
                    "-vf", video, "-af", audio, "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "16", "-pix_fmt", "yuv420p", "-video_track_timescale", "120000",
                    "-c:a", "pcm_s24le", "-t", f"{frames/fps:.12f}", str(stage / name)])
            actual = probe(stage / name, count=True)
            require(int(actual["video"]["nb_read_frames"]) == frames, f"Frame loss in keep {cut['id']}.")
            entries += [f"file '{name}'", f"duration {frames/fps:.12f}"]
        listing = stage / "parts.ffconcat"
        listing.write_text("ffconcat version 1.0\n" + "\n".join(entries) + "\n")
        complete = stage / "complete.mp4"
        ffmpeg(["-loglevel", "error", "-f", "concat", "-safe", "1", "-i", str(listing),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(complete)])
        output.hardlink_to(complete)


def probe(path, count=False):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", *(["-count_frames"] if count else []),
        "-show_format", "-show_streams", "-of", "json", str(path)
    ])
    data = json.loads(result)
    return {kind: next((stream for stream in data["streams"] if stream["codec_type"] == kind
                        and not stream.get("disposition", {}).get("attached_pic")), None)
            for kind in ("video", "audio")}


def measure(path):
    log = ffmpeg(["-loglevel", "info", "-i", str(path), "-map", "0:a:0", "-vn",
                  "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    reading = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    return {"lufs": reading["input_i"], "truePeakDbTP": reading["input_tp"]}



def decoded_audio(path, rate):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                                   "-map", "0:a:0", "-ac", "1", "-ar", str(rate),
                                   "-f", "s16le", "-"])
    samples = array("h", raw)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def audio_alignment(dialogue, encoded, cuts, fps):
    """Measure local lag from decoded dialogue before and after every join."""
    rate = 2000
    source = decoded_audio(dialogue, rate)
    target = decoded_audio(encoded, rate)
    window = rate // 3
    search = rate // 8
    frames = {0, cuts[-1]["to"] - round(fps)}
    for cut in cuts[1:]:
        frames.update((max(0, cut["from"] - round(.55 * fps)), cut["from"] + round(.15 * fps)))
    results = []
    for frame in sorted(frames):
        start = round(frame * rate / fps)
        kept = source[start:start + window]
        energy = sum(sample * sample for sample in kept)
        if len(kept) < window or energy < len(kept) * 90**2:
            continue
        scores = []
        for lag in range(-min(start, search), search + 1):
            offset = start + lag
            mixed = target[offset:offset + window]
            power = sum(sample * sample for sample in mixed)
            if len(mixed) == window and power:
                cross = sum(a * b for a, b in zip(kept, mixed))
                scores.append((cross / math.sqrt(energy * power), -abs(lag), lag))
        if scores:
            score, _, lag = max(scores)
            results.append({"frame": frame, "lagMs": round(1000 * lag / rate, 2),
                            "similarity": round(score, 3), "needsReview": score < .65 or abs(lag) > rate / fps})
    return results


def report_delivery(plan, video, output, dialogue=None, transcript=None):
    output.mkdir(parents=True, exist_ok=False)
    video = video.resolve()
    streams = probe(video, count=True)
    picture, audio = (streams[key] for key in ("video", "audio"))
    canvas = plan["canvas"]
    fps = canvas["fps"]
    require(picture is not None and audio is not None, "Delivery needs video and audio streams.")
    frames = int(picture["nb_read_frames"])
    rate = picture["avg_frame_rate"].split("/")
    actual_fps = float(rate[0]) / float(rate[1])
    require((picture["width"], picture["height"]) == (canvas["width"], canvas["height"]),
            "Encoded canvas does not match the plan.")
    require(abs(actual_fps - fps) < 0.01 and frames == plan["duration"],
            "Encoded frame count or frame rate does not match the plan.")
    require(abs(float(audio["duration"]) - frames / fps) <= max(1 / fps, .05),
            "Encoded audio duration differs from picture.")
    ffmpeg(["-loglevel", "error", "-xerror", "-i", str(video), "-f", "null", "-"])
    checks = {0, frames - 1, min(frames - 1, round(1.5 * fps))}
    for cut in plan["cuts"][1:]:
        checks.update(cut["from"] + offset for offset in (-2, -1, 0, 1, 2))
    for scene in plan["scenes"]:
        if scene["role"] in ("hook", "payoff", "cta"):
            checks.add((scene["from"] + scene["to"]) // 2)
    for effect in plan["effects"]:
        start, end = effect["from"], effect["to"]
        checks.update((start, min(start + round(fps * .2), end - 1), (start + end)//2, end - 1))
        for value in effect["events"].values():
            for frame in value if isinstance(value, list) else [value]:
                checks.update((frame - 1, frame, frame + 1))
    frame_files = []
    for frame in sorted(frame for frame in checks if 0 <= frame < frames):
        target = output / f"frame-{frame:05d}.jpg"
        ffmpeg(["-loglevel", "error", "-ss", f"{max(0, frame - .05)/fps:.12f}", "-i", str(video),
                "-frames:v", "1", "-vf", "scale=360:-2", "-update", "1", str(target)])
        require(target.is_file(), f"Could not decode frame {frame}.")
        frame_files.append(target.name)
    report = {"frames": frames, "fps": actual_fps, "seconds": frames / fps, "canvas": canvas,
              "videoCodec": picture["codec_name"], "audioCodec": audio["codec_name"],
              "audioSeconds": float(audio["duration"]), "decoded": True, "mix": measure(video),
              "dialogue": measure(dialogue) if dialogue else None,
              "audioAlignment": audio_alignment(dialogue, video, plan["cuts"], fps) if dialogue else [],
              "reviewFrames": frame_files, "joins": [cut["from"] for cut in plan["cuts"][1:]]}
    if transcript:
        from edit_alignment import transcription_flags
        report["transcriptionFlags"] = transcription_flags(plan, video, read_json(transcript))
    write_json(output / "report.json", report)
    return report
