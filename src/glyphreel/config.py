"""Static settings: character ramps, colour themes, speeds, file types."""

# Ordered dark -> bright. Add your own ramp here and it shows up in the UI.
RAMPS = {
    "Classic": " .:-=+*#%@",
    "Dense": " .'`^,:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    "Blocks": " ░▒▓█",
    "Binary": " 01",
}

# None = use the video's own colours; a tuple = single-colour (mono) theme.
THEMES = {
    "Color": None,
    "Green": (60, 255, 90),
    "Amber": (255, 176, 0),
    "White": (235, 235, 235),
}

ROTATIONS = [0, 90, 180, 270]  # degrees clockwise

SPEEDS = [0.25, 0.5, 1.0, 1.5, 2.0, 4.0]

VIDEO_TYPES = [
    ("Video files", "*.mp4 *.mkv *.avi *.mov *.webm *.m4v"),
    ("All files", "*.*"),
]
