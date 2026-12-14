import wave

import numpy as np
from piper_tts import PiperVoice, SynthesisConfig

RATE = 22050


def stamp(t):
    s, ms = divmod(round(t * 1000), 1000)
    return f"00:{s // 60:02}:{s % 60:02},{ms:03}"


def speaker(lines,folder,pace,who):
    name=("dmitri","denis")[who]
    model=PiperVoice.load(f"voices/ru_RU-{name}-medium.onnx")
    for i,(person,line) in enumerate(lines):
        if person!=who:
            continue
        chunks=[b.audio_float_array for b in model.synthesize(line,SynthesisConfig(length_scale=pace))]
        x=np.concatenate(chunks)
        active=np.flatnonzero(abs(x)>.012)
        if not len(active):
            raise ValueError(f"Silent line {i}")
        x=x[max(0,active[0]-900):active[-1]+1800]
        if who:
            x=np.interp(np.arange(0,len(x),1.09),np.arange(len(x)),x)
        np.save(folder/f"line-{i}.npy",(x*(.76/np.max(abs(x)))).astype("float32"))
        print("Speech",i+1,len(lines),flush=True)


def assemble(lines,folder):
    import imageio_ffmpeg as ff
    import subprocess
    sizes=[len(np.load(folder/f"line-{i}.npy",mmap_mode="r")) for i in range(len(lines))]
    gaps=[int(RATE*(.59 if i==len(lines)-2 else .38)) for i in range(len(lines))]
    secs=(sum(sizes)+sum(gaps))/RATE+1.18
    long=len(lines)>=20
    # Keep speech natural. Never fill minutes with silence to pass the gate.
    rate=secs/min(580,max(438,secs)) if long else max(1.,secs/58)
    if not .83<=rate<=1.19:
        raise ValueError(f"Speech outside timing budget: {secs:.1f}s")
    cues,subs=[],[]
    with wave.open(str(folder/"dry.wav"),"wb") as out:
        out.setparams((1,2,RATE,0,"NONE",""))
        out.writeframes(bytes(int(.18*RATE)*2))
        for i,(who,line) in enumerate(lines):
            file=folder/f"line-{i}.npy"
            x=np.load(file)
            start=out.tell()/RATE/rate
            out.writeframes((x*32767).astype("<i2").tobytes())
            file.unlink()
            end=out.tell()/RATE/rate
            cues.append((start,end,who,line))
            subs.append(f"{i+1}\n{stamp(start)} --> {stamp(end)}\n{line}\n\n")
            out.writeframes(bytes(gaps[i]*2))
        out.writeframes(bytes(2*max(RATE,30*RATE-out.tell())))
    (folder/"captions.srt").write_text("".join(subs),encoding="utf8")
    subprocess.run([ff.get_ffmpeg_exe(),"-loglevel","error","-y","-i",str(folder/"dry.wav"),
                    "-filter_threads","1","-af",f"atempo={rate:.7f}",str(folder/"speech.wav")],check=True)
    (folder/"dry.wav").unlink()
    with wave.open(str(folder/"speech.wav"),"rb") as src:
        voice=np.lib.format.open_memmap(folder/"voice.npy",mode="w+",dtype="float32",shape=(src.getnframes(),))
        for pos in range(0,len(voice),RATE):
            voice[pos:pos+RATE]=np.frombuffer(src.readframes(RATE),"<i2")/32767.
    (folder/"speech.wav").unlink()
    audio=np.memmap(folder/"bed.tmp",mode="w+",dtype="float32",shape=voice.shape)
    audio[:]=voice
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
        for pos in range(0,len(audio),RATE):
            f.writeframes((audio[pos:pos+RATE].clip(-1,1)*32767).astype("<i2").tobytes())
    del audio
    (folder/"bed.tmp").unlink()
    voice.flush()
    print("Audio duration",len(voice)/RATE,flush=True)
    return cues,voice


def mix(lines,folder,pace):
    for who in (0,1):
        speaker(lines,folder,pace,who)
    return assemble(lines,folder)
