import json
from pathlib import Path

import numpy as np

from sound import RATE, mix


def load(ep):
    title, cover, *body = (
        Path(f"stories/{ep}.txt").read_text(encoding="utf8").splitlines()
    )
    folder = Path(f"out/pilot-{ep}")
    folder.mkdir(exist_ok=True, parents=True)
    lines = []
    scenes = []
    for s in body:
        if s.startswith("#"):
            scene = s[2:]
        elif s.strip():
            lines.append((int(s.startswith(">")), s.lstrip(">")))
            scenes.append(scene)
    return folder, title, cover, lines, scenes


if __name__ == "__main__":
    import sys

    for ep in list(map(int, sys.argv[1:])) or [1, 2, 3]:
        folder, title, cover, lines, scenes = load(ep)
        cues, v = mix(lines, folder, 1.04 if ep != 3 else 1.07)
        print(ep, len(v) / RATE, flush=True)
        np.save(folder / "voice.npy", v.astype("float32"))
        (folder / "cues.json").write_text(
            json.dumps(cues, ensure_ascii=False), encoding="utf8"
        )
