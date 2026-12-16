import unicodedata

import pytest

from subgen.audio import AudioTrack
from subgen.languages import (
    LANGUAGES,
    Language,
    TrackError,
    match_title,
    normalize,
    pick_track,
)


def test_language_rejects_string_code3s():
    with pytest.raises(TypeError, match="code3s"):
        Language("xx", ("xxx"), "Test")  # type: ignore[arg-type]


def test_normalize_three_letter_tag():
    assert normalize("eng") == "en"


def test_normalize_two_letter_code():
    assert normalize("en") == "en"


def test_normalize_is_case_insensitive():
    assert normalize("EN") == "en"


def test_normalize_messy_input():
    assert normalize("  SPA ") == "es"


def test_normalize_unknown_code_returns_none():
    assert normalize("und") is None


def test_normalize_italian():
    assert normalize("ita") == "it"


def test_normalize_russian():
    assert normalize("rus") == "ru"


def test_normalize_french():
    assert normalize("fra") == "fr"
    assert normalize("fre") == "fr"


def test_normalize_german():
    assert normalize("ger") == "de"
    assert normalize("deu") == "de"


def test_match_title_uppercase_with_extra_text():
    assert match_title("ENGLISH (Director Cut)") == "en"


def test_match_title_unknown():
    assert match_title("Commentary") is None


def test_match_title_empty():
    assert match_title("") is None


def test_match_title_accented_keyword():
    assert match_title("Español 5.1") == "es"


def test_match_title_decomposed_unicode():
    title = unicodedata.normalize("NFD", "Español 5.1")
    assert title != "Español 5.1"
    assert match_title(title) == "es"


def test_match_title_italian():
    assert match_title("Italiano 5.1") == "it"


def test_match_title_russian():
    assert match_title("Russian 5.1") == "ru"
    assert match_title("РУССКИЙ 5.1") == "ru"


def test_match_title_french():
    assert match_title("Français 5.1") == "fr"
    assert match_title("French 5.1") == "fr"
    assert match_title("Francais") == "fr"


def test_keywords_are_nfc():
    for lang in LANGUAGES:
        for keyword in lang.keywords:
            assert unicodedata.is_normalized("NFC", keyword), (
                f"{lang.code2}: {keyword!r} is not NFC"
            )


def _track(index, language=None, title=None):
    return AudioTrack(
        index=index,
        codec_name="aac",
        channels=2,
        sample_rate=48000,
        language=language,
        title=title,
    )


def test_pick_track_no_match_with_many_tracks_raises():
    tracks = [_track(1, "eng"), _track(2, "fre")]
    with pytest.raises(TrackError):
        pick_track(tracks, "es")


def test_pick_track_by_tag():
    tracks = [_track(1, "eng"), _track(2, "spa")]
    assert pick_track(tracks, "es") == tracks[1]


def test_pick_track_tag_beats_title():
    tracks = [_track(1, None, "Spanish commentary"), _track(2, "spa")]
    assert pick_track(tracks, "es") == tracks[1]


def test_pick_track_title_fallback():
    tracks = [_track(1, None, "Español"), _track(2, "eng")]
    assert pick_track(tracks, "es") == tracks[0]


def test_pick_track_first_of_two_matches():
    tracks = [_track(1, "spa"), _track(2, "spa")]
    assert pick_track(tracks, "es") == tracks[0]


def test_pick_track_single_untagged_track_raises():
    tracks = [_track(1)]
    with pytest.raises(TrackError):
        pick_track(tracks, "es")


def test_pick_track_auto_takes_first():
    tracks = [_track(1), _track(2)]
    assert pick_track(tracks) == tracks[0]


def test_pick_track_unlabeled_track_before_match():
    tracks = [_track(1, None), _track(2, "spa")]
    assert pick_track(tracks, "es") == tracks[1]


def test_pick_track_known_tags_no_match():
    tracks = [_track(1, "eng"), _track(2, "eng")]
    with pytest.raises(TrackError):
        pick_track(tracks, "es")


def test_pick_track_first_of_two_title_matches():
    tracks = [_track(1, None, "Español"), _track(2, None, "Spanish")]
    assert pick_track(tracks, "es") == tracks[0]


def test_pick_track_lang_is_normalized():
    tracks = [_track(1, "spa")]
    assert pick_track(tracks, "ES") == tracks[0]
    assert pick_track(tracks, "spa") == tracks[0]


def test_pick_track_no_tracks():
    tracks = []
    with pytest.raises(TrackError):
        pick_track(tracks, None)


def test_pick_track_unknown_lang_raises():
    tracks = [_track(1)]
    with pytest.raises(TrackError, match="unknown language"):
        pick_track(tracks, "xx")


def test_pick_track_match_with_normalized_lang():
    tracks = [_track(1, None, "Español"), _track(2, "eng")]
    assert pick_track(tracks, "ES") == tracks[0]


def test_pick_track_italian_by_title():
    tracks = [_track(1, "eng"), _track(2, "spa"), _track(3, None, "Italiano")]
    assert pick_track(tracks, "it") == tracks[2]


def test_pick_track_russian_by_title():
    tracks = [_track(1, None, "Русский"), _track(2, "eng"), _track(3, None, "Spanish")]
    assert pick_track(tracks, "ru") == tracks[0]


def test_pick_track_french_by_title():
    tracks = [_track(1, None, "Français"), _track(2, "rus")]
    assert pick_track(tracks, "fr") == tracks[0]


def test_pick_track_german_by_title():
    tracks = [_track(1, None, "English"), _track(2, "spa"), _track(3, None, "Deutsch")]
    assert pick_track(tracks, "de") == tracks[2]
