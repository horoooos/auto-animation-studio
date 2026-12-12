import argparse
import json
import subprocess as sp
import uuid

import imageio_ffmpeg as ff
import numpy as np
import skia

from art import frame
from prepare import RATE, load


def render(ep):
    folder, title, cover, lines, scenes = load(ep)
    chapters = list(dict.fromkeys(scenes))
    cues = json.loads((folder / "cues.json").read_text(encoding="utf8"))
    assert lines == [(w, s) for _, _, w, s in cues]
    voice = np.load(folder / "voice.npy", mmap_mode="r")
    duration = len(voice) / RATE
    assert 420 <= duration <= 600 if ep == 3 else 30 <= duration <= 60, duration
    frame(ep, 0, "", cover, 1, 0, 0, 0.7, "", True).save(str(folder / "cover.png"))
    meta = {
        "title": title,
        "description": lines[0][1]
        + " Фантастическая история Макса из серии «А что, если…».",
        "tags": ["Макс", "анимация", "фантастика"],
        "chapters": {s: round(cues[scenes.index(s)][0], 2) for s in chapters},
    }
    (folder / "metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf8"
    )
    video = folder / f"{uuid.uuid4().hex}.tmp.mp4"
    size = "1920x1080" if ep == 3 else "1080x1920"
    fps = 12
    args = [
        ff.get_ffmpeg_exe(),
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra"
        if skia.Surface(1, 1).makeImageSnapshot().colorType()
        == skia.ColorType.kBGRA_8888_ColorType
        else "rgba",
        "-s",
        size,
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        str(folder / "mix.wav"),
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-r",
        "24",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        str(video),
    ]
    i = 0
    with sp.Popen(args, stdin=sp.PIPE) as proc:
        for n in range(round(duration * fps)):
            t = n / fps
            if i + 1 < len(cues) and cues[i + 1][0] - 0.08 <= t:
                i += 1
            _start, _end, who, line = cues[i]
            samples = voice[int(t * RATE) : int((t + 0.07) * RATE)]
            mouth = min(1.0, np.sqrt(np.mean(samples**2)) * 10)
            proc.stdin.write(
                frame(
                    ep,
                    chapters.index(scenes[i]),
                    scenes[i],
                    cover,
                    t,
                    i,
                    who,
                    mouth,
                    line,
                ).tobytes()
            )
            if n % 360 == 0:
                print(ep, t, flush=True)
    if proc.returncode:
        raise RuntimeError("Encoding failed")
    sp.run(
        [
            args[0],
            "-v",
            "error",
            "-xerror",
            "-i",
            str(video),
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    video.replace(folder / "episode.mp4")
    print("Validated", ep, duration, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("episodes", nargs="*", type=int, default=[1, 2, 3])
    for ep in parser.parse_args().episodes:
        render(ep)
