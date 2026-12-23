# subgen

Generate accurate `.srt` subtitles for any video, in **any language**, 100% locally.

Pipeline: **FFmpeg** (pick + extract the audio track) → **`faster-whisper`**
(transcribe) → **wav2vec2 forced alignment** (exact word timings) →
subtitle-friendly `.srt`.

> **Status:** 🚧 Early build — milestone 6 of 12 (proper subtitle cues).
> Transcription works end to end; cue splitting, timing alignment and batch
> processing are still to come. See [PLAN.md](PLAN.md) for the roadmap.

## Setup (once)

Requires [`uv`](https://docs.astral.sh/uv/) and `ffmpeg` on your PATH.

```
uv sync
```

## Use

### Works now

List a file's audio tracks:

```
uv run subtitle tracks movie.mkv                  # index, language tag, codec, channels, title
```

Extract one audio track as 16 kHz mono WAV (what the speech models expect):

```
uv run subtitle extract movie.mkv -o movie.wav              # first audio track
uv run subtitle extract movie.mkv -o movie.wav --lang es    # the Spanish track
uv run subtitle extract movie.mkv -o movie.wav --track 2    # a specific track
```

Transcribe to `.srt`:

```
uv run subtitle transcribe movie.mkv                        # first track, language auto-detected
uv run subtitle transcribe movie.mkv --lang es              # Spanish track, transcribed as Spanish
uv run subtitle transcribe movie.mkv --track 1 --lang en    # this track, and it's English
uv run subtitle transcribe movie.mkv --model large-v3       # bigger model, slower, more accurate
```

Writes `movie.<lang>.srt` next to the video.

**How the track is chosen:** `--lang` picks the first track whose language tag
matches (`eng`, `spa`, …), then falls back to track titles (`"Español 5.1"`). If no
track matches, it stops and lists the tracks. `--lang` currently knows English,
Spanish, Italian, French, German and Russian, as 2- or 3-letter codes (`fr`, `fre`
and `fra` all work). Without `--lang`, Whisper detects the language itself and
isn't limited to that list. Pass `--track` (the **absolute stream
index** shown by `tracks`; index 0 is usually video) to choose one yourself. This
is the way to handle files whose tracks aren't tagged.

The first run downloads the Whisper model (~500 MB for `small`) to a local cache.
Output is currently one cue per Whisper segment — readable, but not yet shaped
to subtitle conventions.

### Planned

| Feature | Milestone |
|---|---|
| Proper cues: ≤42 chars/line, ≤2 lines, ≤6 s, split on pauses and sentence ends | M6 |
| Frame-accurate word timings (wav2vec2 forced alignment) | M8 |
| Batch (`*.mkv`), `--prompt` name hints, skip silence, filter hallucinations | M9 |
| `subtitle translate movie.es.srt --to en` (LLM, cue-for-cue) | M11 |

Either way, finish with a manual pass in a subtitle editor (Subtitle Edit,
Aegisub) to fix words and timings.

## Tests

```
uv run pytest            # fast tests (under a second)
uv run pytest -m slow    # also runs Whisper on the test fixture (~35 s)
```

The fast tests include probing and track selection on a small committed
six-language video, `tests/fixtures/multilang.mkv`. See
[tests/fixtures/README.md](tests/fixtures/README.md) for what's in it and how
it's built.

## Notes

- Everything in the core pipeline runs on-device — no API, no per-file cost.
  (The optional `translate` step is the one exception; it uses the Claude API.)
- Keep video clips and movies **out of git** — they're large and not code.
