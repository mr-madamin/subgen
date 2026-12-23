# Test fixtures

## `multilang.mkv`

A 14.5 s, 527 KB video with six audio tracks: the same poem read in six languages.
Used to test track probing, `--lang`/`--track` selection and transcription on a
real multi-track container.

| Stream | Language tag | Title | What it exercises |
|---|---|---|---|
| 1 | `eng` | Original | tag match; auto picks the first track |
| 2 | `spa` | Español | Spanish transcription |
| 3 | *(untagged)* | Italiano | title fallback (no language tag) |
| 4 | `rus` | Русский | Cyrillic text and titles |
| 5 | `fre` | Français | ISO 639-2/**B** code |
| 6 | `deu` | Deutsch | ISO 639-2/**T** code |

Video: 180×320, 4 fps, no audio of its own, all metadata stripped, and longer
than every audio track (the longest, French, is 14.1 s), so nothing is padded.
Audio: mono 16 kHz AAC (what Whisper uses). Tracks shorter than the video simply
end early.

With the `small` model, Whisper detects every track's language at ≥0.99. Exact
wording varies between models and versions (`vales` → `veils`, `облако` →
`облакар`), so tests should assert the detected language and at most one robust
word per track, never a full line.

### Tests that use it

Tests get the path through the `multilang` fixture in `tests/conftest.py` (just name
it as a test parameter; don't import it). The tests live in `tests/test_fixture_media.py`:

| Test | What it checks | Speed |
|---|---|---|
| `test_probe_tracks_*` | ffprobe sees 6 tracks with the indices, tags and titles above | fast |
| `test_pick_track_real_file` | `--lang` picks the right track (no `--lang` → track 1), incl. `it` by title and `fra`/`ger` across B/T codes | fast |
| `test_extract_audio_real_file` | extracting a non-default track gives a 16 kHz mono PCM WAV | fast |
| `test_transcribe_cues` | Whisper auto-detects each track's language, hears one robust word (`cloud`, `nube`, `nuvola`, `холмами`, `nuage`, `wolke`), and every cue's timing sits inside the clip | slow (~35 s) |

The Whisper tests are marked `slow` and skipped by default:

```
uv run pytest            # fast tests only
uv run pytest -m slow    # just the Whisper tests (downloads the small model on first run)
```

### Provenance and licensing

- **Video:** filmed by the repo author. Location and device metadata removed.
- **Text:** William Wordsworth, *I Wandered Lonely as a Cloud*, first stanza
  (1807), public domain. The five translations were written for this fixture.
- **Voices:** synthesized

### Rebuilding

The raw sources (`autumn-video.mp4` and `en/es/it/ru/fr/de.wav`) live in
`media/fixture-src/`, which is git-ignored, so they're only on the author's machine.
`autumn-video.mp4` is already shrunk to its final size, so the script copies it in
without re-encoding and only muxes the streams. To regenerate:

```
tests/fixtures/make_multilang.sh media/fixture-src
```
