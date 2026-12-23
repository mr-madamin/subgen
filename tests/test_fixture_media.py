import pytest

from subgen.audio import extract_audio, probe_tracks
from subgen.languages import pick_track
from subgen.transcribe import transcribe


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


@pytest.mark.parametrize(
    "index, lang, word",
    [
        (1, "en", "cloud"),
        (2, "es", "nube"),
        (3, "it", "nuvola"),
        (4, "ru", "холмами"),
        (5, "fr", "nuage"),
        (6, "de", "wolke"),
    ],
)
@pytest.mark.slow
def test_transcribe_cues(multilang, tmp_path, index, lang, word):
    audio_path = extract_audio(multilang, tmp_path / "audio.wav", index)
    cues, detected_lang = transcribe(audio_path)
    assert detected_lang == lang
    assert word in " ".join([cue.text for cue in cues]).lower()
