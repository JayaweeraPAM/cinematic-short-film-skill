"""light_check.py "renders/MRQ_Preview/LS_Film_S01/*.exr" [more globs, one per shot] [--ev 0] [--night]
Finds lighting faults in rendered frames, EXR or PNG: broken pixels, blown or crushed areas, fireflies, flicker, and brightness jumps between shots given together (give shots of the same place and time). Exit 1 on a fault. It cannot judge beauty: look at the frames too."""
import argparse,glob,re,sys,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
def load(f,ev):
    if f.lower().endswith(".exr"):
        import OpenEXR; c=OpenEXR.File(f).channels(); k=next((k for k in ("RGBA","RGB") if k in c),None); x=(c[k].pixels[...,:3] if k else np.stack([c[q].pixels for q in "RGB"],-1)).astype(np.float32); n=float((~np.isfinite(x)).mean()); x=np.clip(np.nan_to_num(x,posinf=500.),0,500)*2**ev*.6; y=((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)).clip(0,1); return n,y**(1/2.2),x@np.float32([.2126,.7152,.0722])
    x=cv2.imdecode(np.fromfile(f,np.uint8),cv2.IMREAD_COLOR)[...,::-1].astype(np.float32)/255; return 0.,x,(x**2.2)@np.float32([.2126,.7152,.0722])
def stat(q):
    f,ev=q; n,y,l=load(f,ev); g=y@np.float32([.2126,.7152,.0722]); b=cv2.medianBlur(l.astype(np.float32),5); fire=int(((l>8*b+1.5)).sum()); t=cv2.resize(g,(16,9),interpolation=cv2.INTER_AREA); return dict(nan=n,blown=float((y.min(-1)>.985).mean()),crush=float((g<.012).mean()),fire=fire/g.size*1e6,mean=float(g.mean()),key=float(np.exp(np.log(g+.01).mean())),t=t)
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("shots",nargs="+"); p.add_argument("--ev",type=float,default=0); p.add_argument("--night",action="store_true"); a=p.parse_args(); bad=[]; K=[]
    for s in a.shots:
        F=sorted(glob.glob(s),key=lambda f:int((re.findall(r"\d+",re.split(r"[\\/]",f)[-1]) or [0])[-1])); 
        if not F: bad.append("no frames: "+s); continue
        with ThreadPoolExecutor(4) as e: S=list(e.map(stat,[(f,a.ev) for f in F]))
        m=lambda k:max(x[k] for x in S); n=re.split(r"[\\/]",s)[-2] if re.search(r"[\\/]",s) else s; T=np.stack([x["t"] for x in S]); fl=0.
        if len(S)>=4: fl=float(np.percentile(np.abs(np.median((T[2:]-2*T[1:-1]+T[:-2]).reshape(len(S)-2,-1),1)),90))   # flicker lifts the whole frame and reverses; movement does not
        k=float(np.median([x["key"] for x in S])); K.append((n,k)); print(f"{n}: {len(F)} frames, brightness {np.mean([x['mean'] for x in S]):.2f}, blown {100*m('blown'):.1f} %, crushed {100*m('crush'):.1f} %, fireflies {m('fire'):.0f} per million, flicker {fl:.4f}")
        if m("nan")>0: bad.append(n+": broken (NaN) pixels, usually a bad material or normal")
        if m("mean")<.004: bad.append(n+": a frame is black")
        if m("blown")>.04: bad.append(n+": large blown-out area; lower exposure or the light")
        if m("crush")>(.75 if a.night else .30): bad.append(n+": large black area; check for missing sky light, or use --night for a night shot")
        if m("fire")>60: bad.append(n+": fireflies; raise samples or roughness, or shrink bright emitters")
        if fl>.012: bad.append(n+": flicker; check auto exposure, Lumen settings, warm-up frames, z-fighting")
        if len(F)<4: print("  (too few frames to test flicker)")
    for (x,u),(y,v) in zip(K,K[1:]):
        if abs(np.log2(v/u))>.9: bad.append(f"brightness jumps between {x} and {y}")
    for b in bad: print("FAULT:",b)
    print("LIGHT","FAILED" if bad else "ok"); sys.exit(bool(bad))
