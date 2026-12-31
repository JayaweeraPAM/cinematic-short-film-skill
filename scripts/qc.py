"""qc.py film.mp4 [--frames N] : decode errors, size, fps, frame count, black or frozen stretches, loudness. Exit 1 on a hard fault. Look at the frames too; numbers do not judge the picture."""
import argparse,json,re,subprocess
from concurrent.futures import ThreadPoolExecutor
p=argparse.ArgumentParser(); p.add_argument("film"); p.add_argument("--frames",type=int); a=p.parse_args()
run=lambda c:subprocess.run(c,capture_output=True,text=True)
J=json.loads(run(["ffprobe","-v","error","-count_packets","-show_streams","-show_format","-of","json",a.film]).stdout); V=next(s for s in J["streams"] if s["codec_type"]=="video"); A=[s for s in J["streams"] if s["codec_type"]=="audio"]; n=int(V["nb_read_packets"]); bad=[]
print(f"{V['width']}x{V['height']} {V['r_frame_rate']} fps, {n} frames, {float(J['format']['duration']):.3f} s, {int(J['format']['size'])/1e6:.1f} MB, audio streams {len(A)}")
if V["r_frame_rate"]!="24/1": bad.append("not 24 fps")
if a.frames and n!=a.frames: bad.append(f"expected {a.frames} frames, found {n}")
ff=lambda *x:run(["ffmpeg","-hide_banner","-nostats","-i",a.film,*x,"-f","null","-"]).stderr
with ThreadPoolExecutor(2) as e:
    v=e.submit(ff,"-an","-vf","scale=640:-2,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-60dB:d=0.25"); s=e.submit(ff,"-vn","-af","ebur128=peak=true") if A else None
    v=v.result(); s=s.result() if s else ""
for l in re.findall(r"black_start.*|freeze_(?:start|duration).*",v): print("look at:",l)
if re.search(r"error while decoding|Invalid data|corrupt",v+s,re.I): bad.append("decode errors")
if s: print("loudness",re.findall(r"I:\s+(\S+) LUFS",s)[-1],"LUFS, true peak",re.findall(r"Peak:\s+(\S+) dBFS",s)[-1],"dBTP (aim about -14 and at most -1)")
print("FAULTS:",bad or "none"); raise SystemExit(bool(bad))
