"""Import WhisperX output and make non-destructive, two-pass cut suggestions."""

from difflib import SequenceMatcher
import os
from pathlib import Path
import re
import subprocess
import unicodedata
from tempfile import TemporaryDirectory

from studio_paths import whisper_python
from edit_media import ffmpeg
from edit_plan import digest, number, read_json, require


def import_alignment(media, raw, method, offset=0):
    offset = number(offset, "Alignment offset")
    phrases = []
    for index, segment in enumerate(raw["segments"], 1):
        start, end = (number(segment[key], key) + offset for key in ("start", "end"))
        require(start < end, f"Invalid WhisperX segment {index}.")
        label = f"p{index:04d}"
        words = []
        for word_index, token in enumerate(segment.get("words", []), 1):
            begin = token.get("start")
            finish = token.get("end")
            timed = (type(begin) in (int, float) and type(finish) in (int, float)
                     and segment["start"] - .08 <= begin < finish <= segment["end"] + .08)
            words.append({"id": f"{label}-w{word_index:03d}", "recognized": token["word"],
                          "start": round(begin + offset, 6) if timed else None,
                          "end": round(finish + offset, 6) if timed else None,
                          "score": token.get("score")})
        phrases.append({"id": label, "start": round(start, 6), "end": round(end, 6),
                        "recognized": segment["text"].strip(), "words": words})
    return {"version": 1, "sha256": digest(media), "method": method, "language": raw.get("language"),
            "offset": offset, "phrases": phrases}


def transcribe(media, *, language, model, offset, duration, offline, threads, chunk_size):
    """Run the locked environment and cache normalized word timing on the source clock."""
    offset = number(offset, "Excerpt start")
    if duration is not None:
        number(duration, "Excerpt duration", .1)
    executable = whisper_python(Path(__file__).resolve().parents[1])
    require(executable.is_file(), "Run studio_setup.py prepare --whisperx first or configure the existing WhisperX environment.")
    with TemporaryDirectory(prefix="content-studio-whisperx-") as directory:
        stage = Path(directory)
        wav = stage / "speech.wav"
        args = ["-loglevel", "error", "-ss", str(offset), "-i", str(media)]
        if duration is not None:
            args += ["-t", str(duration)]
        ffmpeg([*args, "-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
        env = dict(os.environ)
        env.setdefault("MPLCONFIGDIR", str(stage / "matplotlib"))
        if offline:
            env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
        command = [str(executable), "-m", "whisperx", str(wav), "--device", "cpu", "--compute_type", "int8",
                   "--model", model, "--threads", str(threads), "--chunk_size", str(chunk_size),
                   "--vad_method", "pyannote",
                   "--output_format", "json", "--output_dir", directory]
        if language:
            command += ["--language", language]
        subprocess.run(command, env=env, check=True)
        data = read_json(stage / "speech.json")
    result = import_alignment(media, data, f"WhisperX 3.8.6 · {model} · CPU int8 · {chunk_size}s chunks", offset)
    result["excerptDuration"] = duration
    return result


def normalized(text):
    characters = (char if unicodedata.category(char)[0] in {"L", "M", "N"} else " "
                  for char in unicodedata.normalize("NFKC", text).casefold())
    return "".join(characters).split()


def suggest(media, alignment, source, *, silence=.55, pad=.15, noise=-37):
    require(alignment["sha256"] == digest(media), "Alignment does not match the source.")
    number(silence, "Silence minimum", .15, 10)
    number(pad, "Pause padding", 0, silence / 2)
    number(noise, "Silence threshold", -90, -10)
    output = ffmpeg(["-loglevel", "info", "-i", str(media), "-map", "0:a:0", "-vn",
                     "-af", f"silencedetect=noise={noise}dB:d={silence}", "-f", "null", "-"])
    phrases = alignment["phrases"]
    suggestions = {"deadAir": [], "retakes": []}

    aligned_words = [word for phrase in phrases for word in phrase["words"] if word["start"] is not None]

    def context(start, end):
        prior = [w["recognized"] for w in aligned_words if w["end"] <= start]
        later = [w["recognized"] for w in aligned_words if w["start"] >= end]
        if not prior:
            prior = " ".join(p["recognized"] for p in phrases if p["end"] <= start).split()
        if not later:
            later = " ".join(p["recognized"] for p in phrases if p["start"] >= end).split()
        return {"before": prior[-12:], "after": later[:12]}

    for match in re.finditer(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", output):
        end, duration = map(float, match.groups())
        start = max(0, end - duration) + pad
        end -= pad
        if end <= start:
            continue
        words = context(start, end)
        marker = normalized(" ".join(words["before"]))
        last = marker[-1] if marker else ""
        protected = last in {"first", "second", "third", "next", "pehla", "doosra",
                             "dusra", "teesra", "पहला", "दूसरा", "तीसरा", "1", "2", "3"}
        suggestions["deadAir"].append({"source": source, "start": round(start, 4), "end": round(end, 4),
                                       "before": words["before"], "after": words["after"],
                                       "reason": "List beat. Preserve its breathing room." if protected
                                       else "Quiet interval. Listen for a natural pause between ideas.",
                                       "recommendation": "keep" if protected else "listen"})
    for index, first in enumerate(phrases):
        first_words = normalized(first["recognized"])
        for second in phrases[index+1:index+4]:
            if second["start"] - first["end"] > 10:
                break
            second_words = normalized(second["recognized"])
            minimum = min(len(first_words), len(second_words))
            if minimum < 2:
                continue
            is_prefix = len(first_words) < len(second_words) and first_words == second_words[:len(first_words)]
            ratio = SequenceMatcher(None, first_words, second_words, autojunk=False).ratio()
            if not is_prefix and (minimum < 3 or ratio < .72):
                continue
            suggestions["retakes"].append({"source": source, "start": first["start"], "end": first["end"],
                                           "nextStart": second["start"], "first": first["recognized"],
                                           "second": second["recognized"], **context(first["start"], second["end"]),
                                           "reason": "Possible false start before a longer take." if is_prefix
                                           else "Repeated wording. Compare accuracy and delivery.",
                                           "recommendation": "listen"})
            break

    fillers = {"um", "uh", "umm", "uhh", "hmm", "erm", "अं", "उम्"}
    for phrase in phrases:
        words = phrase["words"]
        for index, word in enumerate(words[:-1]):
            following = words[index+1]
            if (word["start"] is None or following["start"] is None or
                    not fillers.intersection(normalized(word["recognized"]))):
                continue
            attached = following["start"] - word["end"] < .12
            if attached:
                suggestions["retakes"].append({"source": source, "start": word["start"], "end": word["end"],
                                              "first": word["recognized"], "second": following["recognized"],
                                              **context(word["start"], word["end"]),
                                              "reason": "Filler is attached to the next word. Listen before cutting.",
                                              "recommendation": "listen"})
    for category, rows in suggestions.items():
        for index, row in enumerate(rows, 1):
            row["id"] = f"{source}-{category}-{index:03d}"
    return suggestions


def transcription_flags(plan, video, transcript):
    require(transcript["sha256"] == digest(video), "Final transcript does not match the encoded video.")
    fps = plan["canvas"]["fps"]
    def heard(phrases, start, end):
        result = []
        for phrase in phrases:
            if phrase["start"] >= end or phrase["end"] <= start:
                continue
            timed = [word for word in phrase["words"] if word["start"] is not None]
            if not timed:
                result.append(phrase["recognized"])
                continue
            result.extend(word["recognized"] for word in timed
                          if start <= (word["start"] + word["end"]) / 2 < end)
        return " ".join(result)

    result = []
    for caption in plan["captions"]:
        found = heard(transcript["phrases"], caption["from"] / fps, caption["to"] / fps)
        expected = [caption["text"], caption.get("sourceSpeech", "")]
        score = max(SequenceMatcher(None, normalized(line), normalized(found)).ratio()
                    for line in expected if line.strip())
        if score < .68:
            result.append({"id": caption["id"], "frame": caption["from"], "expected": caption["text"],
                           "sourceSpeech": expected[1], "recognized": found,
                           "action": "Listen to the encoded phrase and adjacent join."})
    return result
