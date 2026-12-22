import pytest

from subgen.audio import probe_tracks
from subgen.languages import pick_track


def test_probe_tracks_count(multilang):
    assert len(probe_tracks(multilang)) == 6


def test_probe_tracks_indices(multilang):
    tracks = probe_tracks(multilang)
    assert [t.index for t in tracks] == [1, 2, 3, 4, 5, 6]


def test_probe_tracks_languages(multilang):
    tracks = probe_tracks(multilang)
    assert [t.language for t in tracks] == ["eng", "spa", None, "rus", "fre", "deu"]


def test_probe_tracks_titles(multilang):
    tracks = probe_tracks(multilang)
    assert [t.title for t in tracks] == [
        "Original",
        "Español",
        "Italiano",
        "Русский",
        "Français",
        "Deutsch",
    ]


@pytest.mark.parametrize(
    "lang, expected",
    [("en", 1), ("es", 2), ("it", 3), ("ru", 4), ("fra", 5), ("ger", 6)],
)
def test_pick_track_real_file(multilang, lang, expected):
    tracks = probe_tracks(multilang)
    track = pick_track(tracks, lang)
    assert track.index == expected
