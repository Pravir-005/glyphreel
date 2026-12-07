from glyphreel import __version__
from glyphreel.about import AUTHOR, about_text


def test_about_mentions_version_author_and_features():
    text = about_text()
    assert __version__ in text and AUTHOR in text
    assert "FEATURES" in text and "ASCII" in text
