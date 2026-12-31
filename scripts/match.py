"""Prove that a Blender model or map matches a reference image.
match.py solve points.json out.cam.json : find the camera (position, aim, lens) that took the reference. points.json = {"size":[w,h],"points":{"name":{"px":[u,v],"m":[x,y,z]}}} with 6 or more spread-out points, m in Blender metres.
match.py compare ref.png blender_view.png sheet.png [--points points.json --landmarks landmarks.json --view REF_hero] [--silhouette] [--edges]
  Landmarks: average error at most 1 % of frame width, worst 2.5 %. Silhouette (plain background sheets): overlap at least 0.92. The sheet shows reference, Blender, and both outlines. Edges (Unreal still first, Blender view second): at least 75 % of Blender outlines lie within 0.4 % of frame width of an Unreal edge, and no small shift fits better. Use plain materials; heavy texture hides the outlines. This finds camera and placement shifts; sizes are checked by film_plan.py and ue_import_map.py. Exit 1 when it does not match."""
import argparse,json,sys,numpy as np,cv2
def read(f):
    x=cv2.imdecode(np.fromfile(f,np.uint8),cv2.IMREAD_UNCHANGED); assert x is not None,"cannot read "+f
    if x.dtype!=np.uint8: x=(x/x.max()*255).astype(np.uint8)
    return cv2.cvtColor(x,cv2.COLOR_GRAY2BGR) if x.ndim==2 else x
def mask(x):
    if x.shape[2]==4 and x[...,3].min()<250: m=x[...,3]>127
    else:
        l=cv2.cvtColor(x[...,:3],cv2.COLOR_BGR2LAB).astype(np.float32); b=np.concatenate([l[:6].reshape(-1,3),l[-6:].reshape(-1,3),l[:,:6].reshape(-1,3),l[:,-6:].reshape(-1,3)]); m=np.linalg.norm(l-np.median(b,0),axis=-1)>max(12,3*np.linalg.norm(b.std(0)))
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); n,L,s,_=cv2.connectedComponentsWithStats(m)
    if n>1: m=np.isin(L,[i for i in range(1,n) if s[i,4]>.02*s[1:,4].max()]).astype(np.uint8)
    return m
def outline(x):
    g=cv2.GaussianBlur(cv2.cvtColor(x[...,:3],cv2.COLOR_BGR2GRAY),(0,0),1.6); return cv2.dilate(cv2.Canny(g,12,30),np.ones((2,2),np.uint8))>0
if __name__=="__main__":
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest="do",required=True); q=s.add_parser("solve"); q.add_argument("points"); q.add_argument("out"); q=s.add_parser("compare"); [q.add_argument(k) for k in ("ref","view","sheet")]; [q.add_argument("--"+k) for k in ("points","landmarks")]; q.add_argument("--view",dest="key"); [q.add_argument("--"+k,action="store_true") for k in ("silhouette","edges")]; a=p.parse_args()
    if a.do=="solve":
        J=json.load(open(a.points)); w,h=J["size"]; P=[v for v in J["points"].values()]; assert len(P)>=6,"need 6 or more points"; X=np.array([v["m"] for v in P],float); U=np.array([v["px"] for v in P],float); sv=np.linalg.svd(X-X.mean(0),compute_uv=False); assert sv[2]>.02*sv[0],"points lie on one plane: add some at another height or depth"; best=None
        def fit(mm):
            K=np.array([[mm/36*w,0,w/2],[0,mm/36*w,h/2],[0,0,1]]); ok,r,t=cv2.solvePnP(X,U,K,None,flags=cv2.SOLVEPNP_SQPNP)
            if not ok: return 1e9,None,None
            r,t=cv2.solvePnPRefineLM(X,U,K,None,r,t); e=np.linalg.norm(cv2.projectPoints(X,r,t,K,None)[0][:,0]-U,axis=1); R=cv2.Rodrigues(r)[0]
            return (1e9 if ((R@X.T+t)[2]<=0).any() else float(np.sqrt((e**2).mean()))),R,t
        G=np.geomspace(10,300,60)
        for _ in range(4): E=[fit(m)[0] for m in G]; i=int(np.argmin(E)); G=np.linspace(G[max(i-1,0)],G[min(i+1,len(G)-1)],25)
        mm=float(G[int(np.argmin([fit(m)[0] for m in G]))]); e,R,t=fit(mm); assert R is not None and e<1e8,"no camera fits these points"; M=np.eye(4); M[:3,:3]=(np.diag([1,-1,-1])@R).T; M[:3,3]=(-R.T@t)[:,0]
        json.dump(dict(matrix=M.tolist(),lens_mm=mm,rms_px=e,size=[w,h]),open(a.out,"w")); pc=100*e/w; print(f"camera at {M[:3,3].round(2).tolist()} m, lens {mm:.1f} mm, fit error {pc:.2f} % of width"); ok=pc<=1; print("SOLVE","ok" if ok else "POOR: the image's perspective or the assumed sizes are inconsistent; fix the sizes or make a cleaner reference"); sys.exit(not ok)
    r,v=read(a.ref),read(a.view); h,w=v.shape[:2]; ra=r.shape[1]/r.shape[0]
    if abs(ra/(w/h)-1)>.02: sys.exit(f"FAIL: reference is {ra:.3f}:1 and the view is {w/h:.3f}:1; make both 16:9")
    rs=r.shape[1]; r=cv2.resize(r,(w,h),interpolation=cv2.INTER_AREA); bad=[]; done=False; O=np.full((h,w,3),18,np.uint8); O[outline(r)]=(60,160,255); O[outline(v)]=(255,200,60); B=[]
    for x in (r,v): c=x[...,:3].copy(); B.append(np.where(x[...,3:]>0,c,40).astype(np.uint8) if x.shape[2]==4 else c)
    if a.points and a.landmarks:
        A=json.load(open(a.points)); V=json.load(open(a.landmarks))[a.key]; k=[n for n in A["points"] if n in V]; miss=[n for n in A["points"] if n not in V]; assert k,"no shared landmarks"; done=True
        U=np.array([A["points"][n]["px"] for n in k],float)*w/A["size"][0]; W=np.array([V[n] for n in k],float)*w/1280; e=np.linalg.norm(U-W,axis=1)/w*100; i=int(e.argmax()); print(f"landmarks {len(k)}: average {e.mean():.2f} %, worst {e[i]:.2f} % ({k[i]})")
        if miss: bad.append("missing in Blender: "+", ".join(miss))
        if e.mean()>1 or e.max()>2.5: bad.append("landmarks do not match")
        for x,y in zip(U,W): cv2.circle(O,tuple(int(q) for q in x),7,(60,160,255),2); cv2.circle(O,tuple(int(q) for q in y),4,(255,200,60),-1); cv2.line(O,tuple(int(q) for q in x),tuple(int(q) for q in y),(80,80,255),2)
    if a.edges:
        x=cv2.distanceTransform((~outline(r)).astype(np.uint8),cv2.DIST_L2,5); y=outline(v) if v.shape[2]<4 else outline(v)|outline(np.dstack([v[...,3]]*3)); Y=np.argwhere(y); S={}
        for dy in range(-12,13):
            for dx in range(-12,13): q=Y+np.array([dy,dx])*w*.0025; q=q[(q[:,0]>=0)&(q[:,0]<h)&(q[:,1]>=0)&(q[:,1]<w)].astype(int); S[dx,dy]=float((x[q[:,0],q[:,1]]<=.004*w).mean())
        i=S[0,0]; b=max(S,key=S.get); off=np.hypot(*b)*.25; done=True; print(f"edges in place {100*i:.0f} %, best fit at a shift of {off:.2f} % of width ({100*S[b]:.0f} %)")
        if i<.75 or (off>.4 and S[b]-i>.02) or i-np.median(list(S.values()))<.15: bad.append("outlines do not line up")
    if a.silhouette:
        x,y=mask(r),mask(v); i=float((x&y).sum()/max(1,(x|y).sum())); done=True; print(f"silhouette overlap {i:.3f}"); O=(O*.5).astype(np.uint8); O[(x>0)&(y==0)]=(60,60,230); O[(y>0)&(x==0)]=(230,120,40)
        if i<.92: bad.append("silhouette does not match")
    ok,buf=cv2.imencode(".png",np.hstack([*B,O])); buf.tofile(a.sheet)
    if not done: print("NOT MEASURED: give --points and --landmarks, --silhouette, or --edges"); sys.exit(1)
    print("MATCH","FAILED: "+"; ".join(bad) if bad else "ok"); sys.exit(bool(bad))
