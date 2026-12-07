# glyphreel

[![CI](https://github.com/Pravir-005/glyphreel/actions/workflows/ci.yml/badge.svg)](https://github.com/Pravir-005/glyphreel/actions/workflows/ci.yml)
[![PyPI Version](https://img.shields.io/pypi/v/lmbench-llm.svg?logo=pypi&logoColor=white)](https://pypi.org/project/glyphreel/)
[![Tests](https://img.shields.io/github/actions/workflow/status/Pravir-005/glyphreel/ci.yml?branch=main&label=tests)](https://github.com/Pravir-005/glyphreel/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Watch any video as live ASCII art.** glyphreel is a small desktop player that turns MP4 (and MKV, AVI, MOV, WebM) files
into characters in real time - in full colour or classic mono - with sound and multi-language audio tracks.

![glyphreel playing a video in colour](assets/Demo_local.png)
![glyphreel playing a video in colour](assets/Demo_local2.png)


<details>
<summary>Mono theme screenshot</summary>

![glyphreel in green mono with the dense charset](assets/screenshot-mono.png)
</details>

## Features
- **Open any video** from a file dialog or the command line
- **Colour or mono** - the video's own colours, or Green / Amber / White themes
- **Charsets** - Classic, Dense, Blocks, Binary (add your own in `config.py`)
- **Audio with language switching** - pick the audio track (English, Hindi, Malayalam, ...) while playing, or mute
- **Rotate** 0 / 90 / 180 / 270 degrees, **invert**, and a **cell-size** slider for more or less detail
- **Fullscreen** with **auto-hiding controls** that return when you move the mouse to the top or bottom edge
- Play / pause, seek bar, +/-5 s seek, speed 0.25x-4x, loop
- **Save the current ASCII frame** as a PNG

## Requirements
- Python 3.9+ with **Tkinter**
- **ffmpeg** (`ffplay` + `ffprobe`) for sound and audio-track selection. Without it, video still plays silently.

| System | Tkinter | ffmpeg |
|---|---|---|
| Arch | `sudo pacman -S tk` | `sudo pacman -S ffmpeg` |
| Debian / Ubuntu | `sudo apt install python3-tk` | `sudo apt install ffmpeg` |
| Fedora | `sudo dnf install python3-tkinter` | `sudo dnf install ffmpeg` |
| macOS (Homebrew) | `brew install python-tk` | `brew install ffmpeg` |
| Windows | included with python.org installer | [ffmpeg.org](https://ffmpeg.org/download.html), add to `PATH` |

## Install
```bash
# from PyPI (recommended, isolated)
pipx install glyphreel

# or from source
git clone https://github.com/Pravir-005/glyphreel && cd glyphreel
python -m venv .venv && source .venv/bin/activate     # fish: source .venv/bin/activate.fish
pip install -e .
```

## Usage
```bash
glyphreel                  # open the window, then press O
glyphreel movie.mp4        # open a file straight away
python -m glyphreel movie.mp4
glyphreel --version
glyphreel --about          # what it does, features, and who made it
```

### Keyboard shortcuts
| Key | Action | Key | Action |
|---|---|---|---|
| `Space` | play / pause | `C` | cycle colour mode |
| `Left` / `Right` | seek 5 s | `R` | cycle charset |
| `O` | open file | `T` | rotate 90 degrees |
| `F` | fullscreen on / off | `I` | invert brightness |
| `Esc` | leave fullscreen | `L` | loop on / off |
| `H` | auto-hide controls | `A` | next audio track |
| `M` | mute | `Q` | quit |

## How it works
1. **OpenCV** decodes frames; a wall-clock keeps video in sync and drops frames if rendering falls behind.
2. Each character is pre-drawn once into a bitmap **glyph atlas**. A frame is downscaled to the character grid, brightness
   picks the glyph, and **numpy** composes the whole picture in a single operation - no per-character drawing loops.
3. Audio is played by **ffplay** (track chosen with `-ast`, speed via `atempo`), started at the video's current position
   and restarted on seek, pause or speed change. `ffprobe` supplies the track list and language tags.

## Project layout
```
glyphreel/
├── src/glyphreel/
│   ├── config.py      # charsets, themes, speeds, rotations
│   ├── converter.py   # frame -> ASCII image
│   ├── player.py      # OpenCV video wrapper
│   ├── audio.py       # ffprobe / ffplay audio
│   └── app.py         # Tkinter UI + playback loop
├── tests/
├── assets/            # screenshots
├── .github/           # CI, PyPI publish, issue templates
├── CHANGELOG.md  CONTRIBUTING.md  LICENSE  pyproject.toml
```

## Troubleshooting
**`_tkinter.TclError: Can't find a usable init.tcl`** - your Python (often a `uv` standalone build inside a venv) cannot find
its bundled Tcl files. Point to them (bash/zsh use `export`, fish uses `set -x`):
```bash
export TCL_LIBRARY=~/.local/share/uv/python/<your-python>/lib/tcl8.6
export TK_LIBRARY=~/.local/share/uv/python/<your-python>/lib/tk8.6
```
(the folder may be `tcl9.0` / `tk9.0` on newer builds), or create the venv from your system Python instead.

**No sound** - install ffmpeg and make sure `ffplay` and `ffprobe` are on your `PATH`. The Audio box says
"Install ffmpeg for sound" when they are missing.

**Sound is slightly early or late** - adjust `LEAD` at the top of `src/glyphreel/audio.py` (seconds).

**Colours look dull** - use a larger window or a smaller cell size; colour mode keeps each cell's hue at full brightness.

## Known limitations
- Audio is a separate ffplay process, so seeking and pausing leave a short (~0.1-0.3 s) gap and sync is approximate.
- No subtitles yet. Tkinter is required (it ships with most Python installs).

## Roadmap
- Export the ASCII render as GIF / MP4
- Volume control, drag-and-drop, playlist
- Flip / mirror, custom charsets from the UI

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Run `ruff check .` and `pytest` before opening a pull request.

## License
[MIT](LICENSE) (c) 2026 Pravir Nihar Maity
