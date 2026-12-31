"""finish.py "renders/MRQ_4K/*/*.exr" out.mp4 [--audio mix.wav] [--ev 0] [--sat 1] [--grain .006] [--workers 4]
Neutral film grade of scene-linear EXRs (film curve, light halation, fine grain), streamed into H.264 24 fps. Frames are ordered by the number in the file name; gaps and duplicates stop the run.
A starting point: tune the look per film in a project copy."""
import argparse,glob,re,subprocess,sys,numpy as np,cv2,OpenEXR
from functools import partial
from multiprocessing import Pool
def load(f):
    c=OpenEXR.File(f).channels(); k=next((k for k in ("RGBA","RGB") if k in c),None)
    x=c[k].pixels[...,:3] if k else np.stack([c[q].pixels for q in "RGB"],-1)
    x=x.astype(np.float32); assert np.isfinite(x).mean()>.999,("invalid pixels",f); return np.nan_to_num(x,posinf=500.).clip(0,500)
def look(q,a):
    n,f=q; cv2.setNumThreads(1); x=load(f)*2**a.ev; h,w=x.shape[:2]; k=w/1920
    s=cv2.resize(np.clip(x-2.,0,8),(w//4,h//4),interpolation=cv2.INTER_AREA); x+=cv2.resize(cv2.GaussianBlur(s,(0,0),6*k),(w,h))*np.float32([1.,.5,.25])*.06
    l=(x@np.float32([.2126,.7152,.0722]))[...,None]; x=np.maximum(l+(x-l)*a.sat,0)*.6
    y=((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)).clip(0,1); y=np.where(y<=.0031308,12.92*y,1.055*np.maximum(y,1e-8)**(1/2.4)-.055)
    y+=np.random.default_rng(n).normal(0,a.grain,(h,w,1)).astype(np.float32); return (y.clip(0,1)*255+.5).astype(np.uint8).tobytes(),w,h
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("frames"); p.add_argument("out"); p.add_argument("--audio"); p.add_argument("--ev",type=float,default=0); p.add_argument("--sat",type=float,default=1.); p.add_argument("--grain",type=float,default=.006); p.add_argument("--workers",type=int,default=4); a=p.parse_args()
    F=sorted((int(re.search(r"(\d+)\.exr$",f)[1]),f) for f in glob.glob(a.frames)); N=[n for n,_ in F]; assert F,"no frames found"; gap=sorted(set(range(N[0],N[-1]+1))-set(N)); assert not gap,("missing frames",gap[:20]); assert len(N)==len(set(N)),"two files share a frame number"
    P=None
    with Pool(a.workers) as pool:
        for i in range(0,len(F),40):   # small batches keep memory bounded
            for y,w,h in pool.imap(partial(look,a=a),F[i:i+40]):
                if P is None:
                    c=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-"]+(["-i",a.audio] if a.audio else [])
                    P=subprocess.Popen(c+["-map","0:v"]+(["-map","1:a","-c:a","aac","-b:a","320k"] if a.audio else [])+["-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","medium","-crf","15","-maxrate","120M","-bufsize","160M","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-movflags","+faststart",a.out],stdin=subprocess.PIPE)
                P.stdin.write(y)
    P.stdin.close(); r=P.wait(); print("frames",len(F),"range",N[0],N[-1],"encoder exit",r); sys.exit(r)
