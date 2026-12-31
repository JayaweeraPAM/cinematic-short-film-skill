"""film_plan.py film.json [--layout ENV=build/map/layout.json ...] [--map out.png]
Checks the art bible's data file before anything is built: 16:9, fps and quality chosen, no gaps between shots, every asset, reference and move defined.
--layout compares the finished Blender map with the bible (size and position of every listed asset). --map draws each environment from above with its cameras. Exit 1 on a fault."""
import argparse,json,os,sys
SIZE={"1080p":(1920,1080),"1440p":(2560,1440),"4k":(3840,2160)}
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("film"); p.add_argument("--layout",action="append",default=[]); p.add_argument("--map"); a=p.parse_args()
    J=json.load(open(a.film,encoding="utf8")); root=os.path.dirname(os.path.abspath(a.film)); bad=[]; note=[]
    if J.get("aspect")!="16:9": bad.append("aspect must be 16:9")
    if J.get("fps") not in (24,25,30,50,60): bad.append("fps missing: ask the user (24, 25, 30, 50 or 60)")
    if J.get("quality") not in SIZE: bad.append("quality missing: ask the user (1080p, 1440p or 4k)")
    E={e["id"]:e for e in J.get("environments",[])}; A={x["id"]:x for x in J.get("assets",[])}; S=J.get("shots",[])
    if len(E)!=len(J.get("environments",[])) or len(A)!=len(J.get("assets",[])): bad.append("two environments or assets share an id")
    for e in E.values():
        for k in ("level","sun","key_light"):
            if not e.get(k): bad.append(f"environment {e['id']}: no {k}")
    for x in A.values():
        if x.get("env") not in E and x.get("env")!="any": bad.append(f"asset {x['id']}: unknown environment")
        if len(x.get("size_m") or [])!=3: bad.append(f"asset {x['id']}: needs size_m [x,y,z]")
        if not x.get("source"): bad.append(f"asset {x['id']}: no source")
        for r in x.get("refs",[]):
            if not os.path.exists(os.path.join(root,r)): bad.append(f"asset {x['id']}: reference file missing: {r}")
        if x.get("hard") and not x.get("refs"): bad.append(f"asset {x['id']} is marked hard but has no reference image")
        if x.get("hard") and not x.get("match"): note.append(f"asset {x['id']}: hard, Blender match not passed yet")
    last=None; used=set()
    if not S: bad.append("no shots")
    for s in S:
        n=s["id"]
        if last is not None and s["start"]!=last+1: bad.append(f"{n}: starts at {s['start']}, expected {last+1}")
        if s["end"]<s["start"]: bad.append(f"{n}: ends before it starts")
        last=s["end"]
        if s.get("env") not in E: bad.append(f"{n}: unknown environment")
        for k in ("move","why","action","sound","light"):
            if not s.get(k): bad.append(f"{n}: no {k}")
        if not 10<=s.get("lens_mm",0)<=300: bad.append(f"{n}: lens_mm missing or odd")
        c=s.get("cam") or []
        if not c: note.append(f"{n}: no camera keys, so Blender must hold a camera named CAM_{n}")
        elif any(len(k)<7 for k in c) or [k[0] for k in c]!=sorted({k[0] for k in c}) or c[0][0]!=s["start"] or (len(c)>1 and c[-1][0]!=s["end"]): bad.append(f"{n}: cam keys need [frame,x,y,z,aim x,y,z(,lens)], rising, first on start and last on end")
        for x in s.get("assets",[]):
            used.add(x)
            if x not in A: bad.append(f"{n}: asset {x} is not in the bible")
            elif A[x]["env"] not in (s.get("env"),"any"): bad.append(f"{n}: asset {x} belongs to another environment")
    note+= [f"asset {x} is in no shot: cut it or use it" for x in A if x not in used]
    for q in a.layout:
        env,f=q.split("=",1); L=json.load(open(f))
        for x in (x for x in A.values() if x["env"]==env and x.get("at_m")):
            G={}   # copies are named id, id.001, id.002; parts of one copy are id__part
            for o in L:
                b,_,d=o["name"].partition("."); b=b.split("__")[0]
                if b==x["id"]: G.setdefault(d,[]).append(o)
            P=[]
            for g in G.values():
                lo=[min(o["min"][k] for o in g)/100 for k in range(3)]; hi=[max(o["max"][k] for o in g)/100 for k in range(3)]; P.append(([(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,lo[2]],[hi[k]-lo[k] for k in range(3)]))
            if len(P)!=len(x["at_m"]): bad.append(f"map: {x['id']}: bible has {len(x['at_m'])}, Blender has {len(P)}"); continue
            left=P[:]
            for t in x["at_m"]:
                b=min(left,key=lambda v:sum((v[0][k]-t[k])**2 for k in range(3))); left.remove(b); tol=max(.05,.02*max(x["size_m"])); off=max(abs(b[0][k]-t[k]) for k in range(3))
                if off>tol: bad.append(f"map: {x['id']} is {off:.2f} m from its place in the bible")
                sz=[abs(u-v) for u,v in zip(b[1],x["size_m"])]
                if not x.get("turned") and max(sz)>tol: bad.append(f"map: {x['id']} size {[round(v,2) for v in b[1]]} m, bible says {x['size_m']}")
    if a.map:
        import cv2,numpy as np; T=[]
        for e in E.values():
            sh=[s for s in S if s.get("env")==e["id"] and s.get("cam")]; it=[(x,t) for x in A.values() if x.get("env")==e["id"] for t in x.get("at_m",[])]; P=[(k[1],k[2]) for s in sh for k in s["cam"]]+[(t[0]+d*x["size_m"][0]/2,t[1]+d*x["size_m"][1]/2) for x,t in it for d in (-1,1)]
            if not P: continue
            P=np.array(P,float); lo,hi=P.min(0),P.max(0); k=.86*min(1600/max(hi[0]-lo[0],1),900/max(hi[1]-lo[1],1)); c=(lo+hi)/2; I=np.full((900,1600,3),250,np.uint8); f=lambda x,y:(int(800+(x-c[0])*k),int(450-(y-c[1])*k)); tx=lambda t,q,col,z=.5:cv2.putText(I,t,q,0,z,col,1,cv2.LINE_AA)
            for x,t in sorted(it,key=lambda v:-v[0]["size_m"][0]*v[0]["size_m"][1]): w,h=x["size_m"][:2]; cv2.rectangle(I,f(t[0]-w/2,t[1]+h/2),f(t[0]+w/2,t[1]-h/2),(150,170,205) if x.get("hard") else (205,205,205),-1); cv2.rectangle(I,f(t[0]-w/2,t[1]+h/2),f(t[0]+w/2,t[1]-h/2),(90,90,90),1); tx(x["id"],f(t[0]-w/2,t[1]+h/2+6/k),(60,60,60),.42)
            for s in sh:
                K=s["cam"]; cv2.polylines(I,[np.array([f(q[1],q[2]) for q in K])],False,(200,80,20),2,cv2.LINE_AA)
                for q in (K[0],K[-1]): d=np.array([q[4]-q[1],q[5]-q[2]]); d=d/max(np.hypot(*d),1e-6)*38/k; cv2.arrowedLine(I,f(q[1],q[2]),f(q[1]+d[0],q[2]+d[1]),(40,40,220),2,cv2.LINE_AA)
                tx(s["id"],f(K[0][1]+8/k,K[0][2]+8/k),(0,0,180),.6)
            m=10**np.floor(np.log10(300/k)); cv2.line(I,(30,870),(30+int(m*k),870),(0,0,0),3); tx(f"{m:g} m",(30,860),(0,0,0)); tx(f"{e['id']} from above, +Y up. Orange: marked hard. Blue: camera path. Red: aim at start and end",(30,30),(0,0,0),.6); T.append(I)
        if T: cv2.imwrite(a.map,np.vstack(T))
        else: note.append("nothing to draw yet")
    if S: n=S[-1]["end"]-S[0]["start"]+1; print(f"{len(S)} shots, {n} frames, {n/(J.get('fps') or 24):.2f} s, {len(A)} assets ({sum(bool(x.get('hard')) for x in A.values())} hard), {len(E)} environments")
    for x in note: print("note:",x)
    for x in bad: print("FAULT:",x)
    print("PLAN","FAILED" if bad else "ok"); sys.exit(bool(bad))
