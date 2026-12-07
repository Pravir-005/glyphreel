import json
import subprocess
from types import SimpleNamespace

from glyphreel import audio


def test_atempo_chain():
    assert audio.atempo_filter(1.5) == "atempo=1.5"
    assert audio.atempo_filter(0.25) == "atempo=0.5,atempo=0.5"
    assert audio.atempo_filter(4.0) == "atempo=2,atempo=2"


def test_labels():
    t = {"codec": "aac", "channels": 2, "lang": "mal", "title": ""}
    assert audio.track_label(0, t) == "1: Malayalam (aac 2ch)"
    t2 = {"codec": "ac3", "channels": 6, "lang": "xyz", "title": "Commentary"}
    assert audio.track_label(1, t2) == "2: xyz - Commentary (ac3 6ch)"


def test_probe_parses_ffprobe_json(monkeypatch):
    data = {"streams": [{"codec_name": "aac", "channels": 2, "tags": {"language": "eng"}},
                        {"codec_name": "ac3", "channels": 6}]}
    monkeypatch.setattr(audio, "ffmpeg_available", lambda: True)
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: SimpleNamespace(stdout=json.dumps(data)))
    tracks = audio.probe_tracks("x.mp4")
    assert [t["lang"] for t in tracks] == ["eng", "und"]


def test_probe_without_ffmpeg_is_empty(monkeypatch):
    monkeypatch.setattr(audio, "ffmpeg_available", lambda: False)
    assert audio.probe_tracks("x.mp4") == []
