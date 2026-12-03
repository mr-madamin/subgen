# subgen

Generate accurate `.srt` subtitles for any video, in **any language**, 100% locally.

Pipeline: **FFmpeg** (pick + extract the audio track) → **`faster-whisper`**
(transcribe) → **wav2vec2 forced alignment** (exact word timings) →
subtitle-friendly `.srt`.

> **Status:** 🚧 Early build — milestone 5 of 12 (language & track selection).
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
uv run subtitle extract movie.mkv --track 2 -o movie.wav
```

`--track` is the **absolute stream index** shown by `tracks` (index 0 is usually
the video stream, not the first audio track).

Transcribe to `.srt`:

```
uv run subtitle transcribe movie.mkv                  # writes movie.<lang>.srt next to the video
uv run subtitle transcribe movie.mkv --lang es        # force the language (default: auto-detect)
uv run subtitle transcribe movie.mkv --model large-v3 # bigger model, slower, more accurate
```

The first run downloads the Whisper model (~500 MB for `small`) to a local cache.
Output is currently one cue per Whisper segment — readable, but not yet shaped
to subtitle conventions.

### Planned

| Feature | Milestone |
|---|---|
| Pick the audio track by `--lang` (tag, then title) instead of only `--track` | M5 |
| Proper cues: ≤42 chars/line, ≤2 lines, ≤6 s, split on pauses and sentence ends | M6 |
| Frame-accurate word timings (wav2vec2 forced alignment) | M8 |
| Batch (`*.mkv`), `--prompt` name hints, skip silence, filter hallucinations | M9 |
| `subtitle translate movie.es.srt --to en` (LLM, cue-for-cue) | M11 |

Either way, finish with a manual pass in a subtitle editor (Subtitle Edit,
Aegisub) to fix words and timings.

## Notes

- Everything in the core pipeline runs on-device — no API, no per-file cost.
  (The optional `translate` step is the one exception; it uses the Claude API.)
- Keep video clips and movies **out of git** — they're large and not code.
