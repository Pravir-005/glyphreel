"""Tkinter front-end for glyphreel."""
from __future__ import annotations

import argparse
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from . import __version__
from .about import about_text
from .audio import AudioPlayer, probe_tracks, track_label
from .config import RAMPS, ROTATIONS, SPEEDS, THEMES, VIDEO_TYPES
from .converter import build_atlas, fit_grid, frame_to_image, rotate_frame
from .player import VideoPlayer

BG, FG, FIELD = "#15161a", "#d8dae0", "#23242a"


def fmt_time(seconds: float) -> str:
    s = int(max(0, seconds))
    return f"{s // 60:02d}:{s % 60:02d}"


class App(tk.Tk):
    def __init__(self, path: str | None = None):
        super().__init__()
        self.title(f"glyphreel {__version__}")
        self.geometry("1020x700")
        self.minsize(680, 460)
        self.configure(bg=BG)

        self.player: VideoPlayer | None = None
        self.frame = None
        self.last_image = None
        self.photo = None
        self.playing = False
        self._img_item = None
        self._tick_job = self._draw_job = None
        self._base_time = 0.0
        self._base_frame = 0
        self._scrub = False

        self.color_v = tk.StringVar(value="Color")
        self.ramp_v = tk.StringVar(value="Classic")
        self.speed_v = tk.StringVar(value="1x")
        self.rot_v = tk.StringVar(value="0°")
        self.autohide_v = tk.BooleanVar(value=False)
        self._autohide_before = False
        self._fullscreen = False
        self._bars_visible = True
        self._hide_job = None
        self.audio = AudioPlayer()
        self.tracks = []
        self.audio_v = tk.StringVar(value="No audio")
        self.mute_v = tk.BooleanVar(value=False)
        self.cell_v = tk.DoubleVar(value=10)
        self.invert_v = tk.BooleanVar(value=False)
        self.loop_v = tk.BooleanVar(value=True)
        self.time_v = tk.StringVar(value="00:00 / 00:00")

        self._style()
        self._build_ui()
        self._bind_keys()
        if path:
            self.after(150, lambda: self.open_video(path))

    # ---------- UI ----------
    def _style(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure(".", background=BG, foreground=FG, fieldbackground=FIELD, bordercolor=FIELD)
        st.configure("TButton", padding=(10, 5))
        st.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", FG)])

    def _build_ui(self):
        bar = ttk.Frame(self, padding=(8, 6))
        self.top = bar
        ttk.Button(bar, text="Open…", command=self.ask_open).pack(side="left")
        ttk.Button(bar, text="Save PNG", command=self.save_png).pack(side="left", padx=6)
        ttk.Button(bar, text="Fullscreen", command=self.toggle_fullscreen).pack(side="left")
        self.name_lbl = ttk.Label(bar, text="No video loaded")
        self.name_lbl.pack(side="left", padx=10)

        self.canvas = tk.Canvas(self, bg="black", highlightthickness=0, takefocus=True)
        self.canvas.create_text(10, 10, text="Open a video  (O)", fill="#666", tags="hint",
                                anchor="nw", font=("TkDefaultFont", 14))
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Button-1>", lambda e: self.canvas.focus_set())

        self.bottom = ttk.Frame(self)
        tr = ttk.Frame(self.bottom, padding=(8, 4))
        tr.pack(fill="x")
        self.play_btn = ttk.Button(tr, text="Play", width=6, command=self.toggle_play)
        self.play_btn.pack(side="left")
        self.scale = ttk.Scale(tr, from_=0, to=1, command=self._on_scale)
        self.scale.pack(side="left", fill="x", expand=True, padx=10)
        self.scale.bind("<ButtonPress-1>", lambda e: setattr(self, "_scrub", True))
        self.scale.bind("<ButtonRelease-1>", self._on_scale_release)
        ttk.Label(tr, textvariable=self.time_v, width=13).pack(side="left")
        self.audio_cb = self._combo(tr, "Audio", self.audio_v, ["No audio"], 26, self._audio_sync)
        self.audio_cb.configure(state="disabled")
        ttk.Checkbutton(tr, text="Mute", variable=self.mute_v, command=self._audio_sync).pack(side="left", padx=(8, 0))

        op = ttk.Frame(self.bottom, padding=(8, 2, 8, 8))
        op.pack(fill="x")
        self._combo(op, "Colour", self.color_v, list(THEMES), 8)
        self._combo(op, "Charset", self.ramp_v, list(RAMPS), 8)
        self._combo(op, "Rotate", self.rot_v, [f"{r}°" for r in ROTATIONS], 5)
        self._combo(op, "Speed", self.speed_v, [f"{s:g}x" for s in SPEEDS], 6, self._on_speed)
        ttk.Label(op, text="Cell size").pack(side="left", padx=(12, 4))
        ttk.Scale(op, from_=6, to=24, variable=self.cell_v, length=110,
                  command=self._schedule_draw).pack(side="left")
        ttk.Checkbutton(op, text="Invert", variable=self.invert_v, command=self.draw).pack(side="left", padx=(14, 4))
        ttk.Checkbutton(op, text="Loop", variable=self.loop_v).pack(side="left", padx=4)
        ttk.Checkbutton(op, text="Auto-hide", variable=self.autohide_v, command=self._layout).pack(side="left", padx=4)
        self._layout()

    def _combo(self, parent, label, var, values, width, extra=None):
        ttk.Label(parent, text=label).pack(side="left", padx=(12, 4))
        cb = ttk.Combobox(parent, textvariable=var, values=values, width=width, state="readonly")
        cb.pack(side="left")

        def picked(_e):
            self.canvas.focus_set()
            if extra:
                extra()
            self.draw()

        cb.bind("<<ComboboxSelected>>", picked)
        return cb

    def _bind_keys(self):
        self.bind("<space>", lambda e: self.toggle_play())
        self.bind("<Left>", lambda e: self.seek_seconds(-5))
        self.bind("<Right>", lambda e: self.seek_seconds(5))
        self.bind("<o>", lambda e: self.ask_open())
        self.bind("<c>", lambda e: self._cycle(self.color_v, list(THEMES)))
        self.bind("<r>", lambda e: self._cycle(self.ramp_v, list(RAMPS)))
        self.bind("<t>", lambda e: self._cycle(self.rot_v, [f"{r}°" for r in ROTATIONS]))
        self.bind("<i>", lambda e: (self.invert_v.set(not self.invert_v.get()), self.draw()))
        self.bind("<l>", lambda e: self.loop_v.set(not self.loop_v.get()))
        self.bind("<f>", lambda e: self.toggle_fullscreen())
        self.bind("<Escape>", lambda e: self.exit_fullscreen())
        self.bind("<h>", lambda e: self.toggle_autohide())
        self.bind("<Motion>", self._on_motion)
        self.bind("<m>", lambda e: (self.mute_v.set(not self.mute_v.get()), self._audio_sync()))
        self.bind("<a>", lambda e: self._cycle_audio())
        self.bind("<q>", lambda e: self.on_close())
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.canvas.focus_set()

    def _cycle(self, var, values):
        var.set(values[(values.index(var.get()) + 1) % len(values)])
        self.draw()

    # ---------- file / transport ----------
    def ask_open(self):
        path = filedialog.askopenfilename(title="Open video", filetypes=VIDEO_TYPES)
        if path:
            self.open_video(path)

    def open_video(self, path: str):
        try:
            player = VideoPlayer(path)
        except ValueError as e:
            messagebox.showerror("glyphreel", str(e))
            return
        self.pause()
        if self.player:
            self.player.close()
        self.player = player
        self._load_audio_tracks(path)
        self.scale.configure(to=max(1, player.total - 1))
        self.name_lbl.configure(text=os.path.basename(path))
        self.title(f"glyphreel - {os.path.basename(path)}")
        self.frame = player.read()
        self.draw()
        self._update_transport()
        self.play()

    def toggle_play(self):
        if not self.player:
            return self.ask_open()
        self.pause() if self.playing else self.play()

    def play(self):
        if not self.player:
            return
        if self.player.position >= self.player.total - 1:
            self.player.seek(0)
        self.playing = True
        self.play_btn.configure(text="Pause")
        self._rebase()
        self._audio_sync()
        self._tick()

    def pause(self):
        self.playing = False
        self.audio.stop()
        self.play_btn.configure(text="Play")
        if self._tick_job:
            self.after_cancel(self._tick_job)
            self._tick_job = None

    @property
    def speed(self) -> float:
        return float(self.speed_v.get().rstrip("x"))

    def _on_speed(self):
        self._rebase()
        self._audio_sync()

    def _rebase(self):
        if self.player:
            self._base_time, self._base_frame = time.monotonic(), self.player.position

    def seek_seconds(self, delta: float):
        if self.player:
            self.seek_to(self.player.position - 1 + int(delta * self.player.fps))

    def seek_to(self, index: int):
        p = self.player
        if not p:
            return
        p.seek(index)
        frame = p.read()
        if frame is not None:
            self.frame = frame
            self.draw()
        self._rebase()
        self._audio_sync()
        self._update_transport()

    def _on_scale(self, value):
        if self._scrub and self.player:
            self.time_v.set(f"{fmt_time(float(value) / self.player.fps)} / {fmt_time(self.player.duration)}")

    def _on_scale_release(self, _e):
        self._scrub = False
        self.seek_to(int(float(self.scale.get())))

    def _update_transport(self):
        p = self.player
        if not p:
            return
        idx = max(0, p.position - 1)
        if not self._scrub:
            self.scale.set(idx)
        self.time_v.set(f"{fmt_time(idx / p.fps)} / {fmt_time(p.duration)}")

    # ---------- fullscreen / auto-hide ----------
    def _layout(self):
        """Docked bars normally; floating overlay bars when auto-hide is on."""
        for w in (self.top, self.bottom, self.canvas):
            w.pack_forget()
            w.place_forget()
        self.canvas.configure(cursor="")
        if self.autohide_v.get():
            self.canvas.pack(fill="both", expand=True)
            self._bars_visible = False
        else:
            self.top.pack(fill="x")
            self.canvas.pack(fill="both", expand=True)
            self.bottom.pack(fill="x")
            self._bars_visible = True

    def _show_bars(self):
        self.canvas.configure(cursor="")
        if self._bars_visible:
            return
        self.top.place(in_=self.canvas, relx=0, rely=0, relwidth=1)
        self.bottom.place(in_=self.canvas, relx=0, rely=1.0, anchor="sw", relwidth=1)
        self.top.lift()
        self.bottom.lift()
        self._bars_visible = True

    def _hide_bars(self):
        self._hide_job = None
        if not self.autohide_v.get():
            return
        self.top.place_forget()
        self.bottom.place_forget()
        self._bars_visible = False
        self.canvas.configure(cursor="none")  # hide the mouse pointer too

    def _on_motion(self, e):
        if not self.autohide_v.get():
            return
        self.canvas.configure(cursor="")
        y = e.y_root - self.winfo_rooty()
        if y > self.winfo_height() - 150 or y < 60:  # near the bottom or top edge
            if self._hide_job:
                self.after_cancel(self._hide_job)
                self._hide_job = None
            self._show_bars()
        elif self._hide_job is None:
            self._hide_job = self.after(600, self._hide_bars)

    def toggle_autohide(self):
        self.autohide_v.set(not self.autohide_v.get())
        self._layout()

    def toggle_fullscreen(self):
        entering = not self._fullscreen
        if entering:
            self._autohide_before = self.autohide_v.get()
        self._fullscreen = entering
        self.attributes("-fullscreen", entering)
        self.autohide_v.set(True if entering else self._autohide_before)
        self._layout()

    def exit_fullscreen(self):
        if self._fullscreen:
            self.toggle_fullscreen()

    # ---------- audio ----------
    def _labels(self):
        return [track_label(i, t) for i, t in enumerate(self.tracks)]

    def _load_audio_tracks(self, path):
        self.tracks = probe_tracks(path)
        labels = self._labels()
        if labels:
            self.audio_cb.configure(values=labels, state="readonly")
            self.audio_v.set(labels[0])
        else:
            msg = "No audio track" if self.audio.available else "Install ffmpeg for sound"
            self.audio_cb.configure(values=[msg], state="disabled")
            self.audio_v.set(msg)

    def _audio_sync(self):
        """(Re)start or stop the sound so it matches the current play state."""
        self.audio.stop()
        if not (self.playing and self.player and self.tracks) or self.mute_v.get():
            return
        labels = self._labels()
        track = labels.index(self.audio_v.get()) if self.audio_v.get() in labels else 0
        self.audio.start(self.player.path, self.player.position / self.player.fps, self.speed, track)

    def _cycle_audio(self):
        labels = self._labels()
        if len(labels) > 1:
            self.audio_v.set(labels[(labels.index(self.audio_v.get()) + 1) % len(labels)])
            self._audio_sync()

    # ---------- playback loop ----------
    def _tick(self):
        self._tick_job = None
        if not self.playing or not self.player:
            return
        p = self.player
        target = self._base_frame + (time.monotonic() - self._base_time) * p.fps * self.speed
        behind = int(target) - p.position
        if behind > 0:
            p.skip(behind - 1)  # running late: drop frames to stay in sync
            frame = p.read()
            if frame is None:
                if self.loop_v.get():
                    p.seek(0)
                    self._rebase()
                    self._audio_sync()
                else:
                    self.pause()
                    return
            else:
                self.frame = frame
                self.draw()
                self._update_transport()
        self._tick_job = self.after(4, self._tick)

    # ---------- drawing ----------
    def _on_resize(self, _e):
        self._schedule_draw()

    def _schedule_draw(self, *_):
        if self._draw_job:
            self.after_cancel(self._draw_job)
        self._draw_job = self.after(25, self.draw)

    def draw(self):
        self._draw_job = None
        if self.frame is None:
            return
        W, H = max(2, self.canvas.winfo_width()), max(2, self.canvas.winfo_height())
        atlas = build_atlas(RAMPS[self.ramp_v.get()], int(round(self.cell_v.get())))
        frame = rotate_frame(self.frame, int(self.rot_v.get().rstrip("°")))
        h, w = frame.shape[:2]
        cols, rows = fit_grid(w, h, W, H, atlas.cell_w, atlas.cell_h)
        img = frame_to_image(frame, cols, rows, atlas, THEMES[self.color_v.get()], self.invert_v.get())
        self.last_image = img
        self.photo = ImageTk.PhotoImage(Image.fromarray(img))
        self.canvas.delete("hint")
        if self._img_item is None:
            self._img_item = self.canvas.create_image(W // 2, H // 2, image=self.photo)
        else:
            self.canvas.itemconfigure(self._img_item, image=self.photo)
            self.canvas.coords(self._img_item, W // 2, H // 2)

    def save_png(self):
        if self.last_image is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image", "*.png")])
        if path:
            Image.fromarray(self.last_image).save(path)

    def on_close(self):
        self.pause()
        if self.player:
            self.player.close()
        self.destroy()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="glyphreel", description="Play videos as ASCII art.")
    ap.add_argument("video", nargs="?", help="optional video file to open at launch")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    ap.add_argument("--about", action="store_true", help="show what glyphreel does and who made it")
    args = ap.parse_args(argv)
    if args.about:
        print(about_text())
        return
    App(args.video).mainloop()


if __name__ == "__main__":
    main()
