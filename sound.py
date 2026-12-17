import re
import wave

import numpy as np

RATE = 22050


def stamp(t):
    s, ms = divmod(round(t * 1000), 1000)
    return f"00:{s // 60:02}:{s % 60:02},{ms:03}"


def spoken_ru(line):
    """Accent only the speech track. Keep screen text and captions intact."""
    line = re.sub(r"\.{3,}|…+", "…", line.strip())
    line = re.sub(r"[!?]{2,}", lambda m: "?" if "?" in m[0] else "!", line)
    for pattern, word in (
        (r"(?<![Дд]ве )(?<![Тт]ри )(?<![Чч]етыре )Луны", "Луны́"),
        (r"(?:от|до|вокруг|поверхности|размер|радиус|масса|центр|центра|с) Земли", "Земли́"),
        (r"(?:уровень|уровня|капля|стакан|литр|объём|толща|слой|поверхность|много|мало|без|из|для|до|у|под слоем) воды", "воды́"),
        (r"(?:из|до|высота|с крыши|возле|этого|нашего) дома", "до́ма"),
        (r"(?:все|эти|соседние|новые) дома", "дома́"),
        (r"(?:новые|все|появляются|видны|другие) острова", "острова́"),
        (r"(?:край|берег|этого|до|от) острова", "о́строва"),
        (r"(?:за|через|прошло) минуты", "мину́ты"),
        (r"километров", "киломе́тров"), (r"этажей", "этаже́й"),
        (r"миллиардный", "миллиа́рдный"), (r"симуляторе", "симуля́торе"),
        (r"черная", "чёрная"), (r"черную", "чёрную"), (r"черной", "чёрной"),
        (r"еще", "ещё"), (r"идет", "идёт"), (r"пойдет", "пойдёт"),
        (r"солнце", "со́нце"), (r"солнца", "со́нца"), (r"солнцем", "со́нцем"),
        (r"солнцу", "со́нцу"), (r"что", "што"),
    ):
        line = re.sub(r"\b"+pattern+r"\b", lambda m: m[0][:len(m[0])-len(m[0].split()[-1])]+word,
                      line, flags=re.I if not pattern.endswith("Луны") else 0)
    return line


_CLOSERS = '»”"’)]'
_BREAK = re.compile(r'([.!?…])[»”"’)\]]*\s+(?=\S)|\s+[—–]\s+(?=\S)')
_ABBR = re.compile(r"\b(?:[a-zа-яё]|им|рис|стр|см|км|мм|руб|мин|сек|тыс|млн|млрд|проф|акад)\.$", re.I)
_PAUSE = {".": .16, "!": .14, "?": .20, "…": .23, "—": .15, ",": .08, ";": .11, ":": .11}


def _speech_parts(text, final_gap):
    # Keep short thoughts (including commas) in one Piper invocation. Only
    # break long ones on clauses, with a whitespace fallback for lengthy cues.
    while len(text) > 132:
        cuts = [m for m in re.finditer(r"([,;:])\s+", text[:133])
                if 38 <= m.end() <= len(text) - 22]
        if cuts:
            cut = cuts[-1]
            gap = _PAUSE[cut[1]]
        elif len(text) > 190 and (cuts := list(re.finditer(r"\s+", text[65:133]))):
            cut = cuts[-1]
            end = 65 + cut.end()
            yield text[:end].rstrip(), .065
            text = text[end:].lstrip()
            continue
        else:
            break
        yield text[:cut.end()].rstrip(), gap
        text = text[cut.end():].lstrip()
    if text:
        yield text, final_gap


def phrases(text):
    """Split at Russian thought boundaries, returning (speech, pause after)."""
    start = 0
    for boundary in _BREAK.finditer(text):
        mark = boundary[1] or "—"
        # A dot in a decimal does not match _BREAK, and a common abbreviation
        # or initial should not force an extra manual sentence boundary.
        if mark == "." and _ABBR.search(text[:boundary.end(1)]):
            continue
        part = re.sub(r"^[—–]\s+", "", text[start:boundary.end()].strip())
        if part:
            yield from _speech_parts(part, _PAUSE[mark])
        start = boundary.end()
    yield from _speech_parts(re.sub(r"^[—–]\s+", "", text[start:].strip()), 0)


def join_speech(parts):
    """Join Piper chunks without time-warping voiced samples or stacking pads."""
    voiced = []
    for samples, gap_before in parts:
        active = np.flatnonzero(np.abs(samples) > .0015)
        if active.size:
            voiced.append((samples, int(active[0]), int(active[-1])+1, gap_before))
    if not voiced:
        raise ValueError("Silent synthesis")
    out, previous_tail = [], 0
    for i, (samples, first, last, gap) in enumerate(voiced):
        start = max(0, first - round(RATE * (.04 if not i else .018)))
        stop = min(len(samples), last + round(RATE * (.08 if i == len(voiced)-1 else .03)))
        if i:
            silence = max(0, round(RATE*gap) - previous_tail - (first-start))
            out.append(np.zeros(silence, dtype="float32"))
        out.append(samples[start:stop])
        previous_tail = stop-last
    return np.concatenate(out)


def synthesize_cue(model, line, pace, who):
    from piper_tts import SynthesisConfig

    def chunks():
        gap_before = 0
        for phrase, gap_after in phrases(spoken_ru(line)):
            end = phrase.rstrip(_CLOSERS)
            excited = end.endswith("!")
            length = .96 if excited else 1.035 if end.endswith("?") else 1.
            if len(phrase.split()) < 5:
                length *= 1.025
            config = SynthesisConfig(length_scale=pace*length, noise_scale=.68 if excited else .61,
                                     noise_w_scale=.72 if who==2 else .77)
            for audio in model.synthesize(phrase, config):
                yield audio.audio_float_array, gap_before
                gap_before = .14  # A further sentence detected by Piper itself.
            gap_before = gap_after
    return join_speech(chunks())


def speaker(lines,folder,pace,who):
    from piper_tts import PiperVoice
    name=("dmitri","denis","irina","ruslan","dmitri","ruslan")[who]
    model=PiperVoice.load(f"voices/ru_RU-{name}-medium.onnx")
    for i,(person,line) in enumerate(lines):
        if person!=who:
            continue
        x=synthesize_cue(model,line,pace,who)
        np.save(folder/f"line-{i}.npy",(x*(.76/np.max(abs(x)))).astype("float32"))
        print("Speech",i+1,len(lines),flush=True)


def assemble(lines,folder,experiment=None,shots=()):
    import imageio_ffmpeg as ff
    import subprocess
    sizes=[len(np.load(folder/f"line-{i}.npy",mmap_mode="r")) for i in range(len(lines))]
    gaps=[]
    for i,(who,text) in enumerate(lines):
        reply=i+1<len(lines) and lines[i+1][0]!=who
        gap=.48 if i==len(lines)-2 else .34 if text.endswith("?") else .21 if reply else .27
        gaps.append(round(gap*RATE))
    secs=(sum(sizes)+sum(gaps))/RATE+1.18
    long=len(lines)>=20
    # Keep speech natural. Never fill minutes with silence to pass the gate.
    compact=experiment=="compact"
    rate=secs/min(580,max(438,secs)) if long else (secs/min(27.5,max(21,secs)) if compact else secs/min(58,max(21,secs)))
    if compact: rate=min(rate,max(1.075,secs/58))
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
        out.writeframes(bytes(2*RATE))
    (folder/"captions.srt").write_text("".join(subs),encoding="utf8")
    subprocess.run([ff.get_ffmpeg_exe(),"-loglevel","error","-y","-i",str(folder/"dry.wav"),
                    "-filter_threads","1","-af",f"highpass=f=70,acompressor=threshold=0.16:ratio=2:attack=15:release=110:makeup=1.28,atempo={rate:.7f}",str(folder/"speech.wav")],check=True)
    (folder/"dry.wav").unlink()
    with wave.open(str(folder/"speech.wav"),"rb") as src:
        voice=np.lib.format.open_memmap(folder/"voice.npy",mode="w+",dtype="float32",shape=(src.getnframes(),))
        for pos in range(0,len(voice),RATE):
            voice[pos:pos+RATE]=np.frombuffer(src.readframes(RATE),"<i2")/32767.
    (folder/"speech.wav").unlink()
    audio=np.memmap(folder/"bed.tmp",mode="w+",dtype="float32",shape=voice.shape)
    audio[:]=voice*.94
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

    random=np.random.default_rng(814)
    def noise(t,length,volume,span):
        start=int(t*RATE)
        section=audio[start:start+int(length*RATE)]
        if len(section)<span:return
        x=random.normal(0,1,len(section))
        section+=volume*np.hanning(len(section))*np.convolve(x,np.ones(span)/np.sqrt(span),"same")
    for i,(start,end,who,line) in enumerate(cues):
        shot=shots[i] if i<len(shots) else ""
        tense=shot in ("wind","wave","street") or "!" in line
        notes=(147,220,294,349,330,294) if tense else (196,247,294,392,370,294)
        if i<len(cues)-2:
            for j,t in enumerate(np.arange(start,end,.29 if tense else .4)):
                ping(t,notes[(i+j)%6],.011,.55)
                if j%4==0:ping(t,notes[0]/2,.017,1.15)
        if shot in ("wind","wave","ice"):
            noise(start,end-start,.022,64)
        if shot in ("street","bus"):
            for j in range(10):ping(start+j*.12,129-6*j,.024,.41)
            noise(start,1.35,.03,32)
        if shot=="keys" and i<6:
            for at in np.arange(start,end,.135):noise(at,.039,.037,3)
        if shot=="rise" and i in (0,3,5):ping(start,770,.035,.23)
        if shot=="phone" or "звон" in line.lower():
            for j in range(3):ping(start+.16*j,660+220*(j%2),.046,.28)
        if shot=="street" or "побеж" in line.lower():
            for t in np.arange(start,end,.37):noise(t,.115,.07,24)
        if shot=="tea" or "мяч" in line.lower():ping(start+.23,237 if shot=="tea" else 95,.065,.37)
        if i and i<len(shots) and shots[i]!=shots[i-1]:noise(max(0,start-.16),.22,.025,12)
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
