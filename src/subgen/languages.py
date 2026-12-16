import unicodedata
from dataclasses import dataclass

from .audio import AudioTrack

# Canonical language code is ISO 639-1 (code2), e.g. "en" — what --lang and
# faster-whisper use. ffprobe tags (ISO 639-2, code3s) and track titles are
# normalized INTO code2 at the boundary.


class TrackError(Exception):
    """Failed to find track"""


@dataclass(frozen=True)
class Language:
    code2: str
    code3s: tuple[str, ...]
    name: str
    keywords: tuple[str, ...] = ()

    def __post_init__(self):
        if not isinstance(self.code3s, tuple):
            raise TypeError(f"{self.code2}: code3s must be a tuple")


LANGUAGES = [
    Language("en", ("eng",), "English", ("english",)),
    Language("es", ("spa",), "Spanish", ("español", "espanol", "spanish")),
    Language("it", ("ita",), "Italian", ("italian",)),  # also matches "italiano"
    Language("fr", ("fre", "fra"), "French", ("français", "francais", "french")),
    Language("de", ("ger", "deu"), "German", ("deutsch", "german")),
    Language("ru", ("rus",), "Russian", ("russian", "русский")),
]


def normalize(code: str) -> str | None:
    c = code.strip().lower()
    for lang in LANGUAGES:
        if c == lang.code2 or c in lang.code3s:
            return lang.code2
    return None


def match_title(title: str) -> str | None:
    t = unicodedata.normalize("NFC", title.lower())
    for lang in LANGUAGES:
        for keyword in lang.keywords:
            if keyword in t:
                return lang.code2
    return None


def pick_track(tracks: list[AudioTrack], lang=None) -> AudioTrack:
    if len(tracks) == 0:
        raise TrackError("Zero tracks were provided")

    if not lang:
        return tracks[0]

    normalized_lang = normalize(lang)

    if normalized_lang is None:
        raise TrackError(f"unknown language {lang!r}")

    found_by_lang = None
    found_by_title = None

    for track in tracks:
        normalized_track_lang = normalize(track.language) if track.language else None
        normalized_track_title = match_title(track.title) if track.title else None

        if normalized_track_lang == normalized_lang and not found_by_lang:
            found_by_lang = track

        if normalized_track_title == normalized_lang and not found_by_title:
            found_by_title = track

    found_track = found_by_lang or found_by_title

    if found_track is None:
        available = ", ".join(f"{t.index} ({t.language or 'und'})" for t in tracks)
        raise TrackError(
            f"no track matches {lang!r}; available: {available} — pass --track to choose one"
        )

    return found_track
