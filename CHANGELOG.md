# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/) and the project uses [Semantic Versioning](https://semver.org/).

## [0.1.1] - 2026-12-25
### Fixed
- Crash on every launch caused by the missing `--about` argument.

## [0.1.0] - 2026-12-08
### Added
- Tkinter desktop player that renders video as live ASCII art (OpenCV + a numpy glyph atlas).
- Colour mode plus Green / Amber / White mono themes; Classic, Dense, Blocks and Binary character sets.
- Rotate 0 / 90 / 180 / 270 degrees, invert, cell-size (detail) slider, save the current frame as PNG.
- Play / pause, seek bar, +/-5 s seek, speed 0.25x-4x, loop.
- Fullscreen and auto-hiding control bars that reappear at the top / bottom edge.
- Audio playback through ffplay with an audio-track (language) selector and mute.
- `glyphreel [video]` command, `python -m glyphreel`, `--version`.
- `glyphreel --about` prints a feature overview and credits.
