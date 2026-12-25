import pytest

pytest.importorskip("tkinter")

from glyphreel.app import main  # noqa: E402


def test_about_flag_prints_text(capsys):
    main(["--about"])
    assert "WHAT IT DOES" in capsys.readouterr().out
