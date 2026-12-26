from types import SimpleNamespace

from subgen.cues import Word
from subgen.srt import Cue
from subgen.transcribe import _segments_to_cues, _segments_to_words


def _seg(start, end, text, words=()):
    return SimpleNamespace(start=start, end=end, text=text, words=words)


def _word(start, end, text):
    return SimpleNamespace(start=start, end=end, word=text)


def test_maps_segments_to_cues_in_order():
    segs = [_seg(0.0, 1.0, "Hello"), _seg(2.0, 3.5, "there")]
    assert _segments_to_cues(segs) == [Cue(0.0, 1.0, "Hello"), Cue(2.0, 3.5, "there")]


def test_strips_whisper_leading_space():
    (cue,) = _segments_to_cues([_seg(0.0, 1.0, "  The water  ")])
    assert cue.text == "The water"


def test_empty_segments_gives_no_cues():
    assert _segments_to_cues([]) == []


def test_flattens_words_across_segments_in_order():
    segs = [
        _seg(
            0.0, 1.0, " Hi there", [_word(0.0, 0.4, " Hi"), _word(0.5, 1.0, " there")]
        ),
        _seg(2.0, 2.5, " Bye", [_word(2.0, 2.5, " Bye")]),
    ]
    assert _segments_to_words(segs) == [
        Word(0.0, 0.4, " Hi"),
        Word(0.5, 1.0, " there"),
        Word(2.0, 2.5, " Bye"),
    ]


def test_empty_segments_gives_no_words():
    assert _segments_to_words([]) == []


def test_skips_segments_with_no_words():
    segs = [
        _seg(0.0, 0.5, " Hi", [_word(0.0, 0.5, " Hi")]),
        _seg(1.0, 1.5, " ..."),
        _seg(2.0, 2.5, " Bye", [_word(2.0, 2.5, " Bye")]),
    ]
    assert _segments_to_words(segs) == [Word(0.0, 0.5, " Hi"), Word(2.0, 2.5, " Bye")]
