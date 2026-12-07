"""Text shown by `glyphreel --about`."""
from . import __version__
from .audio import ffmpeg_available

AUTHOR = "Pravir Nihar Maity"
GITHUB = "https://github.com/Pravir-005"
REPO = "https://github.com/Pravir-005/glyphreel"


def about_text() -> str:
    audio = "available" if ffmpeg_available() else "unavailable - install ffmpeg to enable sound"
    return f"""\
glyphreel {__version__}
A desktop video player that renders video as live ASCII art.

WHAT IT DOES
  glyphreel decodes a video with OpenCV and redraws every frame as text in real
  time. Characters are pre-rendered into a glyph atlas and composed with numpy,
  so playback stays smooth in full colour as well as in mono.

FEATURES
  - Plays MP4, MKV, AVI, MOV and WebM files
  - Colour mode, or Green / Amber / White mono themes
  - Selectable character sets: Classic, Dense, Blocks, Binary
  - Multi-language audio: switch audio tracks during playback, or mute
  - Rotate 0 / 90 / 180 / 270 degrees, invert brightness, adjustable detail
  - Fullscreen with auto-hiding controls
  - Seek bar, +/-5 s seek, speed 0.25x-4x, loop
  - Export the current ASCII frame as a PNG

QUICK START
  glyphreel movie.mp4       open a video directly
  glyphreel                 open the player, then press O to choose a file
  glyphreel --version       print the version

ENVIRONMENT
  Audio (ffmpeg): {audio}

CREATED BY
  {AUTHOR}
  GitHub:  {GITHUB}
  Project: {REPO}

Released under the MIT License.
"""
