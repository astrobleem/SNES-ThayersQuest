"""Package Thayer's Quest LaserDisc edits with synchronized MSU tracks.

Use zero-based, half-open ranges of the original 30000/1001 Hz tq.m2v.
Both files start at disc frame -16, so the same source index applies to
picture and sound. A chapter is a single cut or a sequence of cuts.
Use (start, end, 'L') or (start, end, 'R') to select an alternate line of
dialogue on both speakers. A plain (start, end) defaults to the left track.
"""
from __future__ import annotations

from numbers import Integral
from pathlib import Path
import subprocess

from q_color import FRAME_BYTES, INPUT_COUNT, cache_video
from msu_package import MsuFrame, _write_msu
import numpy as np

NAME = 'ThayersQuest'
TITLE = "THAYER'S QUEST".ljust(21)
PCM_HEADER = b'MSU1' + bytes(4)
FADE = np.arange(88, dtype=np.float32)[:, None] / 87  # 2 ms at 44.1 kHz


def _spans(chapter):
    if not chapter:
        raise ValueError('Cannot encode an empty chapter')
    parts = [chapter] if isinstance(chapter[0], Integral) else chapter
    for part in parts:
        if len(part) not in (2, 3):
            raise ValueError(f'Invalid video cut: {part!r}')
        a, b = part[:2]
        channel = part[2] if len(part) == 3 else 'L'
        if channel not in ('L', 'R'):
            raise ValueError(f'Unknown dialogue channel: {channel!r}')
        if not (isinstance(a, Integral) and isinstance(b, Integral)
                and 0 <= a < b <= INPUT_COUNT):
            raise ValueError(f'Invalid tq.m2v frame range {a}..{b}')
        # Keep exactly the even source pictures inside [a,b). Rounding an
        # odd start down would flash the previous scene for one picture.
        first, end = (int(a) + 1) // 2, (int(b) + 1) // 2
        if first == end:
            raise ValueError(f'Cut {a}..{b} contains no even source frames')
        yield first, end, channel


def frame_count(chapter):
    return sum(b - a for a, b, _ in _spans(chapter))


def samples(frames):
    """Round the absolute 15000/1001 Hz picture clock to a 44100 Hz clock."""
    return (frames * 147147 + 25) // 50


def _frames(path, spans):
    with path.open('rb') as stream:
        for a, b, _ in spans:
            stream.seek(a * FRAME_BYTES)
            for i in range(a, b):
                data = stream.read(FRAME_BYTES)
                if len(data) != FRAME_BYTES:
                    raise ValueError(f'Truncated picture {i} in {path}')
                yield MsuFrame(data[1280:-256], data[:1280], data[-256:])


def _decode(ogg, ffmpeg):
    cmd = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-nostdin',
           '-i', str(ogg), '-map', '0:a:0', '-ac', '2', '-ar', '44100',
           '-f', 's16le', 'pipe:1']
    audio = np.frombuffer(subprocess.check_output(cmd), '<i2').reshape(-1, 2)
    # tq.ogg ends 19 frames before tq.m2v during the final black/silent
    # tail. Pad only that tail, without stretching dialogue.
    if abs(len(audio) - 74499079) > 1024:
        raise ValueError(f'Unexpected tq.ogg audio duration: {len(audio) / 44100:g} seconds')
    return audio


def _write_track(path, spans, audio):
    t = 0
    with path.open('wb') as f:
        f.write(PCM_HEADER)
        for a, b, channel in spans:
            # Round cumulative duration only once at each boundary. Repeated
            # short edits must not accumulate fractional-sample drift.
            count = samples(t + b - a) - samples(t)
            t += b - a
            start = samples(a)
            frames = np.zeros((count, 2), '<i2')
            part = audio[start:start+count]
            # The two LaserDisc channels sometimes carry mutually
            # exclusive speech. Mirror the selected one without mixing.
            part = part[:, :1] if channel == 'L' else part[:, 1:]
            frames[:len(part)] = part
            # Both sides of an edit meet at zero. Avoid clicks on retries.
            frames[:len(FADE)] = np.rint(frames[:len(FADE)] * FADE)
            frames[-len(FADE):] = np.rint(frames[-len(FADE):] * FADE[::-1])
            f.write(frames.tobytes())


def package(source, intervals, cache, output, workers=4, ffmpeg='ffmpeg'):
    """Write ThayersQuest.msu and one matching .pcm per chapter."""
    source, output = Path(source), Path(output)
    entries = [tuple(_spans(chapter)) for chapter in intervals]
    if not entries:
        raise ValueError('No chapters supplied')
    path = cache_video(source / 'tq.m2v', cache, workers, ffmpeg)
    audio = _decode(source / 'tq.ogg', ffmpeg)
    output.mkdir(exist_ok=True, parents=True)
    chapters = []
    for cid, spans in enumerate(entries):
        count = sum(b - a for a, b, _ in spans)
        _write_track(output / f'{NAME}-{cid}.pcm', spans, audio)
        chapters.append((cid, count, _frames(path, spans), b''))
    _write_msu(output / f'{NAME}.msu', chapters, TITLE, 15, 4)
    print(f'Wrote {len(chapters)} MSU chapters and PCM tracks')
