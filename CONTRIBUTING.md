# Contributing

Thanks for wanting to improve glyphreel! Bug reports, ideas and pull requests are all welcome.

## Dev setup
```bash
git clone https://github.com/Pravir-005/glyphreel && cd glyphreel
python -m venv .venv && source .venv/bin/activate      # fish: source .venv/bin/activate.fish
pip install -e ".[dev]"
```
You also need Tkinter (`python3-tk` / `tk`) and ffmpeg (`ffplay` + `ffprobe`) to run the app. The tests do not need either.

## Before opening a PR
```bash
ruff check .        # lint
pytest              # tests
```
- Keep `converter.py`, `player.py` and `audio.py` free of GUI code so they stay testable.
- Add a test for new logic and a line to `CHANGELOG.md` under "Unreleased".

## Project layout
| Path | Role |
|---|---|
| `src/glyphreel/config.py` | charsets, colour themes, speeds, rotations |
| `src/glyphreel/converter.py` | frame -> ASCII image (glyph atlas + numpy) |
| `src/glyphreel/player.py` | OpenCV video wrapper |
| `src/glyphreel/audio.py` | ffprobe track listing + ffplay playback |
| `src/glyphreel/app.py` | Tkinter UI and the playback loop |

## Releasing (maintainer)
1. Bump the version in `pyproject.toml` and `src/glyphreel/__init__.py`; update `CHANGELOG.md`.
2. `python -m build && twine check dist/*`
3. Tag and publish a GitHub release (`git tag v0.1.0 && git push --tags`). The `publish.yml` workflow uploads to PyPI
   via [trusted publishing](https://docs.pypi.org/trusted-publishers/) - configure it once on PyPI for this repo.
