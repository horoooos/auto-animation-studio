import wave

import numpy as np
from piper_tts import PiperVoice, SynthesisConfig

RATE = 22050


def stamp(t):
    s, ms = divmod(round(t * 1000), 1000)
    return f"00:{s // 60:02}:{s % 60:02},{ms:03}"


def mix(lines, folder, pace):
    voices = [
        PiperVoice.load(f"voices/ru_RU-{v}-medium.onnx") for v in ("dmitri", "denis")
    ]
    track = [np.zeros(int(0.18 * RATE), dtype="float32")]
    cues, subs = [], []
    for i, (who, line) in enumerate(lines):
        x = np.concatenate(
            [
                a.audio_float_array
                for a in voices[who].synthesize(
                    line, SynthesisConfig(length_scale=pace)
                )
            ]
        )
        print("Speech",i+1,len(lines),flush=True)
        active = np.flatnonzero(abs(x) > 0.012)
        x = x[max(0, active[0] - 900) : active[-1] + 1800]
        if who:
            x = np.interp(np.arange(0, len(x), 1.09), np.arange(len(x)), x)
        x = 0.76 * x / np.max(abs(x))
        start = sum(map(len, track)) / RATE
        end = start + len(x) / RATE
        cues.append((start, end, who, line))
        subs.append(f"{i + 1}\n{stamp(start)} --> {stamp(end)}\n{line}\n\n")
        track.extend([x.astype("float32"), np.zeros(int(RATE * (0.59 if i == len(lines) - 2 else 0.38)), dtype="float32")])
    (folder / "captions.srt").write_text("".join(subs), encoding="utf8")
    del voices
    voice = np.concatenate(track + [np.zeros(RATE, dtype="float32")])
    del track
    if len(lines) < 20 and len(voice) < 30 * RATE:
        voice = np.pad(voice, (0, 30 * RATE - len(voice)))
    audio = voice.copy()

    def ping(start, hz, vol, length):
        j = int(start * RATE)
        data = audio[j : j + int(length * RATE)]
        t = np.arange(len(data)) / RATE
        data += (
            vol
            * np.sin(2 * np.pi * hz * t)
            * np.minimum(1, t * 120)
            * np.exp(-5 * t / length)
        )

    for i, t in enumerate(np.arange(0, cues[-2][0], 0.32)):
        if i % 32 >= 16:
            continue
        ping(t, [220, 330, 440, 554, 494, 330, 277, 330][i % 8], 0.013, 0.48)
        if i % 4 == 0:
            ping(t, [110, 82, 92, 73][i // 4 % 4], 0.036, 1.4)
    for i in range(1, len(lines), 9):
        ping(cues[i][0] - 0.15, 880 if i % 2 else 660, 0.075, 0.28)
    for i, hz in enumerate([440, 554, 660, 880]):
        ping(cues[-1][1] + i * 0.12, hz, 0.08, 0.72)
    audio[-300:] *= np.linspace(1, 0, 300)
    with wave.open(str(folder / "mix.wav"), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes((audio.clip(-1, 1) * 32767).astype("<i2").tobytes())
    return cues, voice

