import argparse
import tempfile
from pathlib import Path

from .audio import extract_audio, probe_tracks
from .languages import TrackError, normalize, pick_track
from .srt import write_srt
from .transcribe import transcribe


def cmd_tracks(args):
    for t in probe_tracks(args.video):
        lang = t.language or "und"
        title = f"  {t.title}" if t.title else ""
        print(
            f"[{t.index}] {lang:<4} {t.codec_name} {t.channels}ch {t.sample_rate}Hz{title}"
        )


def cmd_extract(args):
    tracks = probe_tracks(args.video)
    if args.track is not None:
        indices = {t.index for t in tracks}
        if args.track not in indices:
            raise SystemExit(
                f"track {args.track} is not an audio stream; available: {sorted(indices)}"
            )
        index = args.track
    else:
        try:
            track = pick_track(tracks, args.lang)
        except TrackError as e:
            raise SystemExit(str(e))
        print(f"using track {track.index} ({track.language or 'und'})")
        index = track.index
    out = extract_audio(args.video, args.out, index)
    print(f"wrote {out}")


def cmd_transcribe(args):
    lang = None if args.lang == "auto" else normalize(args.lang)
    if args.lang != "auto" and lang is None:
        raise SystemExit(f"unknown language {args.lang!r}")
    tracks = probe_tracks(args.video)
    if args.track is not None:
        indices = {t.index for t in tracks}
        if args.track not in indices:
            raise SystemExit(
                f"track {args.track} is not an audio stream; available: {sorted(indices)}"
            )
        index = args.track
    else:
        try:
            track = pick_track(tracks, lang)
        except TrackError as e:
            raise SystemExit(str(e))
        print(f"using track {track.index} ({track.language or 'und'})")
        index = track.index
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        extract_audio(args.video, wav, index)
        cues, detected = transcribe(wav, lang=lang, model_name=args.model)
        out = Path(args.video).with_suffix("")
        out = out.with_name(f"{out.name}.{detected}.srt")
    write_srt(cues, out)
    print(f"wrote {out} ({len(cues)} cues, {detected})")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="subtitle",
        description="Generate .srt subtitles from video files, in any language",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_tracks = sub.add_parser("tracks", help="list audio tracks")
    p_tracks.add_argument("video", help="input video file")
    p_tracks.set_defaults(func=cmd_tracks)

    p_extract = sub.add_parser("extract", help="extract 16 kHz mono WAV")
    p_extract.add_argument("video")
    p_extract.add_argument("-o", "--out", required=True, help="output .wav path")
    p_extract.add_argument(
        "--track",
        type=int,
        help="absolute stream index from `tracks`; overrides --lang",
    )
    p_extract.add_argument(
        "--lang",
        help="pick the track by language (en, es, ...); default: first audio track",
    )
    p_extract.set_defaults(func=cmd_extract)

    p_tx = sub.add_parser("transcribe", help="transcribe to .srt")
    p_tx.add_argument("video")
    p_tx.add_argument(
        "--track",
        type=int,
        help="absolute stream index from `tracks`; overrides --lang for track choice",
    )
    p_tx.add_argument("--lang", default="auto", help="auto | en | es | …")
    p_tx.add_argument("--model", default="small", help="small | large-v3 | …")
    p_tx.set_defaults(func=cmd_transcribe)

    args = parser.parse_args()
    args.func(args)
