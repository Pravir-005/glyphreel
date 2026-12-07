"""Thin wrapper over cv2.VideoCapture with the few operations the UI needs."""
from __future__ import annotations

import cv2


class VideoPlayer:
    def __init__(self, path):
        self.path = str(path)
        self._cap = cv2.VideoCapture(self.path)
        if not self._cap.isOpened():
            raise ValueError(f"Cannot open video: {self.path}")
        fps = self._cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.fps = fps if 1 <= fps <= 240 else 30.0
        self.total = max(1, int(self._cap.get(cv2.CAP_PROP_FRAME_COUNT)))
        self.width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    @property
    def position(self) -> int:
        """Index of the NEXT frame that read() will return."""
        return int(self._cap.get(cv2.CAP_PROP_POS_FRAMES))

    @property
    def duration(self) -> float:
        return self.total / self.fps

    def read(self):
        ok, frame = self._cap.read()
        return frame if ok else None

    def skip(self, n: int) -> None:
        for _ in range(max(0, n)):
            self._cap.grab()

    def seek(self, index: int) -> None:
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, min(int(index), self.total - 1)))

    def close(self) -> None:
        self._cap.release()
