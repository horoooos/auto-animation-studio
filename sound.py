import hashlib
import json
import os
import re
import wave
from pathlib import Path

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


# Only the explicit Shorts opt-in uses this pinned synthetic Russian voice set.
TINY_VOCA_VERSION = "0.2.3"
TINY_VOCA_ONNXRUNTIME = "1.32.0"
TINY_VOCA_REVISION = "406538817cc365e55b6571c12b81ca74e4cb878c"
TINY_VOCA_FILES = {
    "model.onnx": (21398935, "52427c7cba5cd0ae92634d93fd52ed7fb42935617bb3393f0d89a9d069210f42"),
    "model.json": (928, "7d2e5e81352cc4bf84dad569dc52ce5d1e444e3010685564bdb68b38c68d5ee7"),
}
# egnch/tiny-voca-ru (Apache-2.0); training data egnch/tiny-voca-ru-dataset (CC BY 4.0).
TINY_VOCA_SOURCE = "https://huggingface.co/egnch/tiny-voca-ru/resolve/" + TINY_VOCA_REVISION + "/"
TINY_VOCA_NOTICES = {
    "LICENSE": (11358, "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"),
    "NOTICE": (1167, "b4aa174906ece3851ad63e42f219e00ea289a30ffc37b8d11b812de15b60e3dd"),
}
TINY_VOCA_DIR = Path("voices/tiny-voca/onnx")
_TINY_ROLES = (("M", -.014), ("M", -.042), ("F", .012), ("M", .034), ("M", -.014), ("M", .034))


def short_tts_backend(folder, *, archive=False):
    """Only trusted, validated cloud episode metadata can opt into this backend."""
    if archive:
        return "piper"
    choice = os.environ.get("STUDIO_SHORT_TTS", "piper")
    if choice == "piper":
        return choice
    if choice != "tiny-voca-ru":
        raise ValueError("STUDIO_SHORT_TTS must be piper or tiny-voca-ru")
    episode_format = json.loads((folder / "info.json").read_text(encoding="utf-8")).get("format")
    if episode_format == "Shorts":
        return choice
    if episode_format == "7–10 мин":
        return "piper"  # Tiny is explicitly not enabled for features.
    raise ValueError("Unknown format for the configured Shorts voice")


def check_tiny_voca_files(folder):
    for name, (size, sha) in TINY_VOCA_FILES.items():
        path = folder / name
        if not path.is_file() or path.stat().st_size != size:
            raise ValueError(f"Tiny Voca artifact {name} is unavailable or has the wrong size")
        with path.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != sha:
                raise ValueError(f"Tiny Voca artifact {name} failed its SHA-256 check")


def install_tiny_voca(folder=TINY_VOCA_DIR):
    """Build-time only. Inference uses checked files and never calls a network endpoint."""
    import urllib.request

    folder.mkdir(parents=True, exist_ok=True)
    artifacts = {"onnx/" + name: specs for name, specs in TINY_VOCA_FILES.items()} | TINY_VOCA_NOTICES
    for remote, (size, sha) in artifacts.items():
        name = remote.rsplit("/", 1)[-1]
        part = folder / (name + ".part")
        try:
            sha256 = hashlib.sha256()
            written = 0
            with urllib.request.urlopen(TINY_VOCA_SOURCE + remote, timeout=60) as response, part.open("wb") as file:
                while data := response.read(1024 * 1024):
                    written += len(data)
                    if written > size:
                        raise ValueError(f"Tiny Voca download {name} exceeded its pinned size")
                    file.write(data)
                    sha256.update(data)
            if written != size or sha256.hexdigest() != sha:
                raise ValueError(f"Tiny Voca download {name} did not match the pinned artifact")
            part.replace(folder / name)
        finally:
            part.unlink(missing_ok=True)
    check_tiny_voca_files(folder)


def load_tiny_voca():
    folder = Path(os.environ.get("STUDIO_TINY_VOCA_DIR", str(TINY_VOCA_DIR)))
    try:
        check_tiny_voca_files(folder)
    except ValueError as exc:
        raise ValueError(f"{exc}; Tiny Voca assets require STUDIO_BUILD_TINY_VOCA=1") from exc
    try:
        import onnxruntime
        import tiny_voca_ru
    except ImportError as exc:
        raise ValueError("Tiny Voca runtime not staged; build with STUDIO_BUILD_TINY_VOCA=1") from exc
    if tiny_voca_ru.__version__ != TINY_VOCA_VERSION:
        raise ValueError("Tiny Voca package version mismatch")
    if onnxruntime.__version__ != TINY_VOCA_ONNXRUNTIME:
        raise ValueError("Tiny Voca requires pinned x86_64 CPU onnxruntime==" + TINY_VOCA_ONNXRUNTIME)
    model = tiny_voca_ru.Synthesizer.from_pretrained(
        folder / "model.onnx", backend="onnx", providers=["CPUExecutionProvider"], local_files_only=True,
    )
    if model.sample_rate != 24000 or set(model.voices) != {"M", "F"}:
        raise ValueError("Tiny Voca model metadata mismatch")
    return model


def tiny_voice_text(line):
    """Pronunciation-only hints; do not modify the line used for subtitles."""
    from unicodedata import normalize

    spoken = re.sub(r"([аеёиоуыэюяАЕЁИОУЫЭЮЯ])\u0301", r"+\1", normalize("NFC", line))
    for pattern, replacement in (
        (r"\b([Пп]отян)улся\b", r"\1+улся"),
        (r"\b([Кк]) двери\b", r"\1 дв+ери"),
        (r"\b([Чч]емод)ан\b", r"\1+ан"),
        (r"\b([Пп])ервым\b", r"\1+ервым"),
    ):
        spoken = re.sub(pattern, replacement, spoken)
    return spoken


def synthesize_tiny_cue(model, line, index, who):
    import imageio_ffmpeg as ff
    import subprocess

    voice, pitch = _TINY_ROLES[who]
    take = model.synthesize(
        tiny_voice_text(line), voice=voice, speed=1.07 if index == 0 else .99,
        pitch_shift=pitch, pitch_range=1.10, stress="lite", seed=698+index,
    )
    if take.sample_rate != 24000:
        raise ValueError("Tiny Voca returned an unexpected sample rate")
    src = np.asarray(take.audio, dtype="<f4")
    if src.ndim != 1 or not src.size or not np.isfinite(src).all():
        raise ValueError("Invalid Tiny Voca audio")
    converted = subprocess.run(
        [ff.get_ffmpeg_exe(), "-v", "error", "-f", "f32le", "-ar", "24000", "-ac", "1",
         "-i", "pipe:0", "-ar", str(RATE), "-c:a", "pcm_f32le", "-f", "f32le", "pipe:1"],
        input=src.tobytes(), stdout=subprocess.PIPE, check=True,
    )
    audio = np.frombuffer(converted.stdout, "<f4")
    active = np.flatnonzero(np.abs(audio) > .018)
    if not active.size:
        raise ValueError("Silent Tiny Voca cue")
    out = audio[max(0, active[0]-round(.024*RATE)):min(len(audio), active[-1]+1+round(.050*RATE))].copy()
    fade = min(round(.009*RATE), len(out)//2)
    if fade:
        ramp = np.linspace(0, 1, fade, dtype=np.float32)
        out[:fade] *= ramp
        out[-fade:] *= ramp[::-1]
    return out


def speaker(lines,folder,pace,who,*,archive=False):
    backend = short_tts_backend(folder, archive=archive)
    if backend == "piper":
        from piper_tts import PiperVoice
        name=("dmitri","denis","irina","ruslan","dmitri","ruslan")[who]
        model=PiperVoice.load(f"voices/ru_RU-{name}-medium.onnx")
    else:
        model=load_tiny_voca()
    print("Speech backend",backend,"speaker",who,flush=True)
    for i,(person,line) in enumerate(lines):
        if person!=who:
            continue
        x=(synthesize_tiny_cue(model,line,i,who) if backend == "tiny-voca-ru"
           else synthesize_cue(model,line,pace,who))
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
        speaker(lines,folder,pace,who,archive=True)
    return assemble(lines,folder)
