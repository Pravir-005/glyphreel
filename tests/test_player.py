import cv2
import numpy as np
import pytest

from glyphreel.player import VideoPlayer


@pytest.fixture
def video(tmp_path):
    p = str(tmp_path / "t.mp4")
    w = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"mp4v"), 10, (64, 48))
    for i in range(20):
        w.write(np.full((48, 64, 3), i * 10, np.uint8))
    w.release()
    return p


def test_open_read_seek(video):
    pl = VideoPlayer(video)
    assert pl.width == 64 and pl.height == 48 and pl.total >= 19
    assert pl.read().shape == (48, 64, 3)
    pl.skip(3)
    assert pl.position == 4
    pl.seek(10)
    assert pl.position == 10 and pl.read() is not None
    pl.close()


def test_bad_path_raises():
    with pytest.raises(ValueError):
        VideoPlayer("/nope/missing.mp4")
