import pytest

from subgen.audio import extract_audio, probe_tracks
from subgen.languages import pick_track
from subgen.transcribe import transcribe

# Every audio track ends before this (the longest, French, is 14.1 s).
FIXTURE_SECONDS = 14.5


@pytest.fixture(scope="module")
def tracks(multilang):
    """Probe the fixture once for the whole file instead of once per test.

    Shared between tests, so treat it as read-only.
    """
    return probe_tracks(multilang)


def test_probe_tracks_count(tracks):
    assert len(tracks) == 6


def test_probe_tracks_indices(tracks):
    assert [t.index for t in tracks] == [1, 2, 3, 4, 5, 6]


def test_probe_tracks_languages(tracks):
    assert [t.language for t in tracks] == ["eng", "spa", None, "rus", "fre", "deu"]


def test_probe_tracks_titles(tracks):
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
    [
        pytest.param(None, 1, id="auto"),
        ("en", 1),
        ("es", 2),
        ("it", 3),
        ("ru", 4),
        ("fra", 5),
        ("ger", 6),
    ],
)
def test_pick_track_real_file(tracks, lang, expected):
    assert pick_track(tracks, lang).index == expected


def test_extract_audio_real_file(multilang, tmp_path):
    # Track 3 (untagged Italian) is not the default stream, so this also checks
    # that -map really selects the requested track.
    wav = extract_audio(multilang, tmp_path / "audio.wav", 3)
    (track,) = probe_tracks(wav)
    assert (track.codec_name, track.channels, track.sample_rate) == ("pcm_s16le", 1, 16000)


@pytest.mark.slow
@pytest.mark.parametrize(
    "index, lang, word",
    [
        pytest.param(1, "en", "cloud", id="en"),
        pytest.param(2, "es", "nube", id="es"),
        pytest.param(3, "it", "nuvola", id="it"),
        pytest.param(4, "ru", "холмами", id="ru"),
        pytest.param(5, "fr", "nuage", id="fr"),
        pytest.param(6, "de", "wolke", id="de"),
    ],
)
def test_transcribe_cues(multilang, tmp_path, index, lang, word):
    wav = extract_audio(multilang, tmp_path / "audio.wav", index)
    cues, detected_lang = transcribe(wav)
    assert detected_lang == lang
    assert word in " ".join(cue.text for cue in cues).lower()
    # Timings must be usable for subtitles: each cue has length and sits inside the clip.
    assert all(0 <= cue.start < cue.end <= FIXTURE_SECONDS for cue in cues)
