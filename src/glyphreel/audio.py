"""Audio via the ffmpeg tools: ffprobe lists the tracks, ffplay plays the chosen one."""
from __future__ import annotations

import json
import shutil
import subprocess

# ffplay needs a moment to start; begin the audio slightly ahead so it lines up.
# Raise it if sound lags the picture, lower it if sound comes early.
LEAD = 0.12  # seconds

LANGS = {
    "eng": "English", "hin": "Hindi", "mal": "Malayalam", "tam": "Tamil", "tel": "Telugu",
    "kan": "Kannada", "ben": "Bengali", "mar": "Marathi", "urd": "Urdu", "jpn": "Japanese",
    "kor": "Korean", "fra": "French", "fre": "French", "deu": "German", "ger": "German",
    "spa": "Spanish", "por": "Portuguese", "ita": "Italian", "rus": "Russian",
    "zho": "Chinese", "chi": "Chinese", "ara": "Arabic", "und": "Unknown",
}


def ffmpeg_available() -> bool:
    return bool(shutil.which("ffplay") and shutil.which("ffprobe"))


def probe_tracks(path: str) -> list[dict]:
    """List the audio tracks in a file: [{codec, channels, lang, title}, ...]."""
    if not ffmpeg_available():
        return []
    cmd = ["ffprobe", "-v", "error", "-select_streams", "a",
           "-show_entries", "stream=codec_name,channels:stream_tags=language,title",
           "-of", "json", path]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=15, check=True).stdout
        streams = json.loads(out).get("streams", [])
    except (subprocess.SubprocessError, ValueError, OSError):
        return []
    return [{"codec": s.get("codec_name", "?"), "channels": s.get("channels"),
             "lang": s.get("tags", {}).get("language", "und"),
             "title": s.get("tags", {}).get("title", "")} for s in streams]


def track_label(i: int, t: dict) -> str:
    name = LANGS.get(t["lang"], t["lang"])
    title = f" - {t['title']}" if t["title"] else ""
    ch = f" {t['channels']}ch" if t["channels"] else ""
    return f"{i + 1}: {name}{title} ({t['codec']}{ch})"


def atempo_filter(speed: float) -> str:
    """ffmpeg's atempo only covers 0.5-2.0 per stage on older builds, so chain stages."""
    parts, s = [], speed
    while s > 2.0:
        parts.append(2.0)
        s /= 2.0
    while s < 0.5:
        parts.append(0.5)
        s *= 2.0
    parts.append(s)
    return ",".join(f"atempo={p:g}" for p in parts)


class AudioPlayer:
    def __init__(self):
        self.available = ffmpeg_available()
        self._proc = None

    def start(self, path: str, start_sec: float, speed: float = 1.0, track: int = 0):
        self.stop()
        if not self.available:
            return
        cmd = ["ffplay", "-nodisp", "-vn", "-sn", "-autoexit", "-loglevel", "quiet",
               "-ss", f"{max(0.0, start_sec + LEAD * speed):.3f}", "-ast", f"a:{track}"]
        if abs(speed - 1.0) > 1e-6:
            cmd += ["-af", atempo_filter(speed)]
        cmd += ["-i", path]
        try:
            self._proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            self._proc = None

    def stop(self):
        p, self._proc = self._proc, None
        if p and p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=1)
            except subprocess.TimeoutExpired:
                p.kill()
