"""Only the current production day, starting at 23:00 MSK. No client-supplied scripts or URLs."""
import json, os, re, sys, threading, subprocess, urllib.request, shutil
from hashlib import file_digest
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path("/tmp/episodes")
URL = "https://raw.githubusercontent.com/horoooos/auto-animation-studio/main/editions/"
lock = threading.Lock()
jobs = {}
attempts = {}
errors = {}
receipts = {}
from editor import ARCHIVE_RENDER_DIGESTS, LONG, TIMES, archive_render_digest, archived_render_input


def today():
    return str((datetime.now(timezone(timedelta(hours=3)))+timedelta(hours=1)).date())


def script(row, slot):
    if (not isinstance(row,dict) or type(slot) is not int or not 0<=slot<len(TIMES)
            or row.get("format") != ("7–10 мин" if slot in LONG else "Shorts")):
        raise ValueError("Format")
    # Content fields, including source.mode and review flags, are not authority.
    if not archived_render_input(row,slot):
        raise ValueError("Archive input required")
    lines=row["script"]
    if row.get("shots") and len(lines)!=len(row["shots"]):
        raise ValueError("Storyboard")
    count=len(" ".join(lines).split())
    if not (950<=count<=1320 if slot in LONG else 42<=count<=112):
        raise ValueError("Script length")
    other=2 if row.get("scene")=="spin" else row.get("guest",1)
    return [(other if s.startswith(">") else 0,s.lstrip(">")) for s in lines]


UPLOAD_LIMIT = 47_000_000
AUDIO_KBPS = 96


def video_budget(seconds):
    # Allow two seconds of VBV burst, plus 2 MB for MP4 tables and rate drift.
    return min(5500, int(((UPLOAD_LIMIT-2_000_000)*8/1000 - AUDIO_KBPS*seconds)/(seconds+2)))


def movie(folder, slot):
    import numpy as np
    import imageio_ffmpeg as ff
    import art as a
    import identity
    from editor import TOPICS
    RATE=22050
    from math import sin, cos
    row = json.loads((folder/"info.json").read_text())
    approved_lines = script(row,slot)
    cues = json.loads((folder/"cues.json").read_text())
    if [(cue[2],cue[3]) for cue in cues] != approved_lines:
        raise ValueError("Cue/script mismatch")
    identity.cover(dict(row, cover="cover.png"), folder)
    if slot in LONG:
        for index in (1,2):
            identity.cover(dict(row,cover=f"cover{index}.png",variant=index),folder)
    voice = np.load(folder/"voice.npy", mmap_mode="r")
    duration = len(voice)/RATE
    wide = slot in LONG
    if not (420 <= duration <= 600 if wide else 20 <= duration <= 60):
        raise ValueError(f"Duration {duration}")
    w,h = (960,540) if wide else (540,960)
    fps = 18 if wide else 30
    mouth = 0.
    # Keep layout in design units. Skia rasterizes paths and glyphs at full resolution.
    width,height=2*w,2*h
    frame=bytearray(width*height*4)
    info=a.sk.ImageInfo.MakeN32Premul(width,height)
    surface=a.sk.Surface.MakeRasterDirect(info,frame,width*4)
    surface.getCanvas().scale(2,2)
    pix = "bgra" if info.colorType()==a.sk.ColorType.kBGRA_8888_ColorType else "rgba"
    exe = ff.get_ffmpeg_exe()
    output = str(folder/"episode.mp4")
    kbps=video_budget(duration)
    cmd = [exe,"-loglevel","error","-y","-filter_threads","1","-threads","1",
           "-f","rawvideo","-pix_fmt",pix,"-s",f"{width}x{height}","-r",str(fps),"-i","-",
           "-i",str(folder/"mix.wav"),"-c:v","libx264","-threads","1","-preset","veryfast",
           "-crf","20","-maxrate",f"{kbps}k","-bufsize",f"{2*kbps}k","-pix_fmt","yuv420p",
           "-c:a","aac","-b:a",f"{AUDIO_KBPS}k","-movflags","+faststart",output]
    title = row["title"].lower()
    i = 0
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
        for n in range(round(duration*fps)):
            t=n/fps
            if i+1<len(cues) and t>=cues[i+1][0]:
                i+=1
            start,end,who,line=cues[i]
            u=max(0,min(1,(t-start)/max(.01,end-start)))
            a.c=c=surface.getCanvas()
            samples=voice[int(t*RATE):int((t+.07)*RATE)]
            target=min(1.,np.sqrt(np.mean(samples**2))*10)
            mouth += (target-mouth)*(.78 if target>mouth else .47)
            if row.get("scene")=="spin" or (row.get("scene")=="city" and not wide) or row.get("scene")=="studio":
                a.stage(row,i,t,u,line,who,mouth,wide)
                a.subtitles(line,u,who,w,h,wide,t/duration)
                p.stdin.write(frame)
                continue
            if row.get("scene") in ("basket","jump") and not wide:
                sample=voice[int(t*RATE):int((t+.07)*RATE)]
                a.experiment(row["scene"],i,u,t,0 if who else min(1.,np.sqrt(np.mean(sample**2))*10))
                a.subtitles(line,u,who,w,h,wide,t/duration)
                p.stdin.write(frame)
                continue
            c.clear(a.col("161c43" if "снег" not in title else "365688"))
            for x,y,r in a.stars[:70]:
                a.dot((x-t*3)%w,y*h/850,r,a.W)
            floor=405 if wide else 710
            c.save()
            c.translate(10*sin(t*.5),0)
            x,y=(670,216) if wide else (352,290)
            if "лун" in title:
                a.dot(x,y,112,"cbcfea")
                for dx,dy in [(46,53),(-74,15),(-20,-64)]:
                    a.dot(x+dx,y+dy,21,"afb0d6")
                yy=y+70-119*abs(sin(t*1.6))
                if "монет" in line:
                    a.dot(x,yy,21,a.A)
                else:
                    a.line(x-42,yy+22,x+34,yy-21,15,a.A)
                    a.line(x-33,yy+18,x-22,yy+35,12,a.A)
                    a.dot(x+38,yy-24,24,a.A)
                    a.dot(x+38,yy-24,12,a.N)
                if i>=2:
                    a.box(x-22,y+80,62,81,12,a.N)
                    a.box(x-80,y+134,120,38,12,a.N)
            elif "снег" in title:
                down = i>=len(cues)-3
                a.line(x+64,180,x+64,floor,10,a.N)
                if not down:
                    a.poly("6389ab",(x+54,189),(0,floor),(x+50,floor))
                a.dot(x+64,185,24,a.N if down else a.A)
                for k in range(65):
                    a.dot((k*41+15*sin(k+t))%w,110+(k*81+(1 if down else -1)*t*88)%(floor-110),3,a.W)
                a.prop("letter",x-40,230+60*sin(t) if not down else floor-98,.74,t)
            elif wide and row.get("scene")=="city":
                a.city(row["shots"][i],i,t,u,line)
            elif wide and "пирог" in title:
                count=1
                for pos,num in [(1,3),(5,1),(15,2),(20,3),(26,1),(28,2),(29,4),(30,8),(32,16),(36,0),(44,2),(45,1),(50,16),(55,1),(60,2),(63,1),(67,2)]:
                    if i>=pos:
                        count=num
                a.box(386,105,549,276,24,"39284c")
                for k in range(4):
                    a.box(406+130*k,120,110,133,11,"596289")
                for k in range(36):
                    a.dot(410+k*13,132+(k*29+t*25)%109,2,a.W)
                a.box(390,318,555,78,9,"a86854")
                a.label(f"× {count}",665,159,38,a.B)
                for k in range(count):
                    cols=min(count,4)
                    a.prop("pie",666+(k%cols-(cols-1)/2)*112,252+((k//4)-(count-1)//4/2)*49,.39 if count>4 else .63,t+k)
            else:
                kind=TOPICS[row["topic"]][1]
                if kind=="planet":
                    identity.planet(x,y,105)
                else:
                    a.prop(kind,x,y+12*sin(t),1+.12*sin(t),t)
            samples=voice[int(t*RATE):int((t+.07)*RATE)]
            target=min(1.,np.sqrt(np.mean(samples**2))*10)
            mouth += (target-mouth)*(.78 if target>mouth else .47)
            size=(1.03 if wide else 1.24)+.05*cos(t)
            a.hero((222 if wide else 154)+24*sin(.8*t),floor-size*181,size,t,0 if who else mouth,i%2==0,(row["shots"][i]=="street" if row.get("scene")=="city" else i%4==1))
            c.restore()
            a.box(0,floor,w,h-floor,0,a.N)
            if row.get("scene")!="city":
                a.label(row["hook"],w/2,80,40,a.A,w-55)
            words=line.split()
            group=7 if wide else 4
            j=(min(len(words)-1,int(u*len(words)))//group)*group
            a.label(" ".join(words[j:j+group]),w/2,floor+81,39,a.B if who else a.W,w-44)
            a.box(0,h-11,w*t/duration,11,0,a.B)
            p.stdin.write(frame)
    if p.returncode:
        raise RuntimeError("Encoder failed")
    subprocess.run([exe,"-v","error","-xerror","-threads","1","-i",output,"-map","0:v","-map","0:a","-f","null","-"],check=True)
    size=(folder/"episode.mp4").stat().st_size
    probe=subprocess.run([exe,"-hide_banner","-i",output,"-map","0:v:0","-c","copy",
                          "-frames:v","1","-f","null","-"],capture_output=True,text=True,check=True)
    stream=next((l for l in probe.stderr.splitlines() if "Video: h264" in l),"")
    if f"{width}x{height}" not in stream or f"{fps} fps" not in stream:
        raise ValueError(f"Unexpected video stream: {stream}")
    print("Validated stream",stream.strip(),flush=True)
    if size>=UPLOAD_LIMIT:
        raise ValueError(f"Upload size exceeded: {size}")
    print("Validated duration and size",duration,size,flush=True)
    (folder/"duration").write_text(str(round(duration,2)))


def render_receipt(folder,row,slot):
    """Machine integrity only; this never grants editorial release approval."""
    approved_lines = script(row,slot)
    stored_row = json.loads((folder/"info.json").read_text())
    stored_cues = json.loads((folder/"cues.json").read_text())
    if not archived_render_input(stored_row,slot) or [(cue[2],cue[3]) for cue in stored_cues] != approved_lines:
        raise ValueError("Render artifacts do not match archive input")
    files = ("episode.mp4","cues.json","captions.srt","cover.png","info.json","duration")
    hashes = {}
    for name in (*files,"cover1.png","cover2.png"):
        path = folder/name
        if name not in files and not path.is_file():
            continue
        with path.open("rb") as f:
            if os.fstat(f.fileno()).st_size <= 0:
                raise ValueError("Empty render artifact")
            hashes[name] = file_digest(f,"sha256").hexdigest()
    return dict(archiveInputSha256=archive_render_digest(row,slot), artifacts=hashes,
                independentReleaseReview=False)


def ready_archive(key):
    receipt = receipts.get(key)
    expected = ARCHIVE_RENDER_DIGESTS.get(key)
    return (receipt if jobs.get(key)=="ready" and expected is not None
            and receipt is not None and receipt.get("archiveInputSha256")==expected else None)


def verify_artifact(handle, digest):
    matches = isinstance(digest,str) and file_digest(handle,"sha256").hexdigest()==digest
    if matches:
        handle.seek(0)
    return matches


def run(key,slot):
    folder=ROOT/key
    try:
        # Validate before reading or cleaning any local render files.
        if key not in ARCHIVE_RENDER_DIGESTS:
            raise ValueError("Archive input required")
        with urllib.request.urlopen(URL+key[:10]+".json",timeout=25) as f:
            data=json.load(f)
        row=data["items"][slot]
        if data["day"]!=key[:10] or row["id"]!=key:
            raise ValueError("Invalid day")
        script(row,slot)
        for old in list(jobs):
            if old[:10]<key[:10] and re.fullmatch(r"\d{4}-\d\d-\d\d-[0-6]",old):
                jobs.pop(old,None)
                receipts.pop(old,None)
                shutil.rmtree(ROOT/old,ignore_errors=True)
        folder.mkdir(parents=True,exist_ok=True)
        (folder/"info.json").write_text(json.dumps(row,ensure_ascii=False))
        for phase in ("voice","movie"):
            jobs[key]=phase
            subprocess.run([sys.executable,__file__,phase,key,str(slot)],check=True,timeout=7200)
        receipts[key]=render_receipt(folder,row,slot)
        jobs[key]="ready"
    except Exception as e:
        print(key,repr(e),flush=True)
        receipts.pop(key,None)
        errors[key]=jobs.get(key,"queued")+" · "+type(e).__name__
        jobs[key]="failed"
    finally:
        for tmp in folder.glob("line-*.npy"):
            tmp.unlink(missing_ok=True)
        for name in ("voice.npy","mix.wav","dry.wav","speech.wav","bed.tmp"):
            (folder/name).unlink(missing_ok=True)
        lock.release()


class Handler(BaseHTTPRequestHandler):
    def send(self,data,code=200):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin","https://horoooos.github.io")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        m=re.fullmatch(r"/build/([0-6])",self.path)
        if not m:
            return self.send({},404)
        key=today()+"-"+m[1]
        if key not in ARCHIVE_RENDER_DIGESTS:
            return self.send({"state":"blocked","reason":"archive_only"},409)
        if (jobs.get(key) and (jobs[key]!="failed" or attempts.get(key,0)>=2)) or not lock.acquire(False):
            return self.send({"state":jobs.get(key,"busy")})
        attempts[key]=attempts.get(key,0)+1
        errors.pop(key,None)
        receipts.pop(key,None)
        jobs[key]="queued"
        threading.Thread(target=run,args=(key,int(m[1])),daemon=True).start()
        self.send({"state":"queued"},202)

    def do_GET(self):
        if self.path=="/":
            states = {k:v for k,v in jobs.items() if v!="ready" or ready_archive(k)}
            return self.send({"day":today(),"jobs":states,"slots":len(TIMES),"errors":errors,
                              "renderScope":"immutable_archive_only",
                              "output":{"shorts":"1080x1920","long":"1920x1080","maxBytes":UPLOAD_LIMIT},
                              "retryable":[k for k in list(errors) if attempts.get(k,0)<2]})
        m=re.fullmatch(r"/(\d{4}-\d\d-\d\d-[0-6])/(episode\.mp4|cover[12]?\.png|info\.json|duration|captions\.srt)",self.path)
        if not m:
            return self.send({},404)
        receipt=ready_archive(m[1])
        digest=receipt["artifacts"].get(m[2]) if receipt else None
        if not digest:
            return self.send({},404)
        path=ROOT/m[1]/m[2]
        try:
            if path.resolve().parent != (ROOT/m[1]).resolve():
                return self.send({},404)
            f=path.open("rb")
        except OSError:
            return self.send({},404)
        with f:
            if not verify_artifact(f,digest):
                return self.send({},404)
            self.send_response(200)
            self.send_header("Content-Type",{"mp4":"video/mp4","png":"image/png","json":"application/json"}.get(path.suffix[1:],"text/plain; charset=utf-8"))
            self.send_header("Content-Length",str(os.fstat(f.fileno()).st_size))
            self.send_header("X-Render-SHA256",digest)
            self.end_headers()
            shutil.copyfileobj(f,self.wfile)


if __name__=="__main__":
    if len(sys.argv)==1:
        ThreadingHTTPServer(("0.0.0.0",int(os.getenv("PORT","10000"))),Handler).serve_forever()
    else:
        phase,key,slot=sys.argv[1:]
        folder=ROOT/key
        import resource
        if phase=="voice":
            roles=sorted({w for w,_ in script(json.loads((folder/"info.json").read_text()),int(slot))})
            for step in [f"voice{w}" for w in roles]+["assemble"]:
                # Release large temporary ONNX tensors between lines on glibc.
                env=dict(os.environ,MALLOC_MMAP_THRESHOLD_="65536",MALLOC_TRIM_THRESHOLD_="65536")
                subprocess.run([sys.executable,__file__,step,key,slot],check=True,env=env)
        elif re.fullmatch("voice[0-5]",phase):
            import numpy as np
            # Limit ONNX to one worker on a fractional CPU container.
            import onnxruntime as ort
            original_session=ort.InferenceSession
            def cpu_session(path_or_bytes,sess_options=None,*args,**kwargs):
                opts=sess_options or ort.SessionOptions()
                opts.enable_cpu_mem_arena=False
                opts.enable_mem_pattern=False
                opts.intra_op_num_threads=1
                opts.inter_op_num_threads=1
                return original_session(path_or_bytes,opts,*args,**kwargs)
            ort.InferenceSession=cpu_session
            from sound import speaker
            row=json.loads((folder/"info.json").read_text())
            speaker(script(row,int(slot)),folder,1.10 if int(slot) in LONG else 1.025,int(phase[-1]))
        elif phase=="assemble":
            from sound import assemble
            row=json.loads((folder/"info.json").read_text())
            cues,_=assemble(script(row,int(slot)),folder,row.get("experiment"),row.get("shots",[]))
            (folder/"cues.json").write_text(json.dumps(cues))
        else:
            movie(folder,int(slot))
        print("Peak KiB",phase,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
