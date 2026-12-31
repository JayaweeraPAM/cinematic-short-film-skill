"""blender -b map.blend --python blender_cameras.py -- film.json OUTDIR [--env ID] [--ref hero.cam.json ...]
Bakes one camera per shot, every frame, into OUTDIR/cameras.json for ue_import_cameras.py, and saves plain check pictures (first, middle, last frame) from the same cameras.
A camera object named CAM_<shot> in the .blend wins; otherwise the path comes from the shot's keys in film.json. --ref draws the map from a camera solved by match.py, for comparison with a reference image.
Empties named LM_<name> are landmarks; their pixel positions go to landmarks.json. The .blend is not saved."""
import bpy,sys,os,json,math,argparse
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(); p.add_argument("film"); p.add_argument("out"); p.add_argument("--env"); p.add_argument("--ref",action="append",default=[]); a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
J=json.load(open(a.film,encoding="utf8")); O=os.path.abspath(a.out); os.makedirs(O,exist_ok=True); SC=bpy.context.scene; FPS=J["fps"]; H=8; bad=[]; shots=[]; LM={}
LV={e["id"]:e["level"] for e in J["environments"]}
for c in bpy.data.collections:
    if c.name.startswith("_"):
        for o in c.all_objects: o.hide_render=o.hide_viewport=True
R=SC.render; R.engine="BLENDER_WORKBENCH"; R.resolution_x,R.resolution_y,R.resolution_percentage=1280,720,100; R.film_transparent=True; R.image_settings.file_format="PNG"; R.image_settings.color_mode="RGBA"; R.fps=FPS
D=SC.display.shading; D.light="STUDIO"; D.color_type="MATERIAL"; D.show_cavity=True
cd=bpy.data.cameras.new("bake"); cam=bpy.data.objects.new("bake",cd); SC.collection.objects.link(cam); cd.sensor_fit="HORIZONTAL"; cd.sensor_width=36; cd.clip_start=.02; cd.clip_end=1e5; SC.camera=cam
def look(e,t): return (Vector(t)-Vector(e)).to_track_quat("-Z","Y").to_matrix().to_4x4()
def still(n,M,lens):
    cam.matrix_world=M; cd.lens=lens; R.filepath=f"{O}/{n}.png"; bpy.ops.render.render(write_still=True); bpy.context.view_layer.update(); I=M.inverted(); q={}
    for o in bpy.data.objects:
        if o.name.startswith("LM_"):
            v=I@o.matrix_world.translation
            if v.z<-1e-4: q[o.name[3:]]=[640+v.x/-v.z*lens/36*1280,360-v.y/-v.z*lens/36*1280]
    LM[n]=q
def spline(K,u):   # Catmull-Rom through the keys with real frame spacing, so uneven keys do not lurch
    u=min(max(u,K[0][0]),K[-1][0]); i=max(0,min(len(K)-2,next((j for j in range(len(K)-1) if u<=K[j+1][0]),len(K)-2)))
    d=K[i+1][0]-K[i][0]; t=(u-K[i][0])/d
    def m(j,k): l,r=max(j-1,0),min(j+1,len(K)-1); return (K[r][k]-K[l][k])/(K[r][0]-K[l][0])
    return [(2*t**3-3*t*t+1)*K[i][k]+(t**3-2*t*t+t)*d*m(i,k)+(-2*t**3+3*t*t)*K[i+1][k]+(t**3-t*t)*d*m(i+1,k) for k in range(1,8)]
def ease(t,e):
    if e=="none": return t
    if e=="in": return t*t*(3-t)/2
    if e=="out": return 1-(1-t)**2*(2+t)/2
    return t*t*(3-2*t)
def hand(f,s,k):   # small, slow, repeatable camera breathing in degrees
    t=f/FPS; return s*(.55*math.sin(2*math.pi*.37*t+k)+.3*math.sin(2*math.pi*.91*t+2.1*k)+.15*math.sin(2*math.pi*1.73*t+3.7*k))
for r in a.ref: q=json.load(open(r)); still("REF_"+os.path.basename(r).split(".")[0],Matrix(q["matrix"]),q["lens_mm"])
for s in J["shots"]:
    if a.env and s["env"]!=a.env: continue
    n=s["id"]; F=range(s["start"],s["end"]+1); src=bpy.data.objects.get("CAM_"+n); M=[]
    if src and src.type=="CAMERA":
        for f in F:
            SC.frame_set(f); o=src.evaluated_get(bpy.context.evaluated_depsgraph_get()); c=o.data; w=o.matrix_world.copy(); q=c.dof.focus_object
            M.append((Matrix.LocRotScale(w.translation,w.to_quaternion(),None),c.lens*36/c.sensor_width,(q.matrix_world.translation-w.translation).length if q else (c.dof.focus_distance or 10)))
    elif s.get("cam"):
        K=[list(k)+([s["lens_mm"]] if len(k)<8 else []) for k in s["cam"]]
        for f in F:
            v=K[0][1:8] if len(K)==1 else spline(K,s["start"]+(s["end"]-s["start"])*ease((f-s["start"])/max(1,s["end"]-s["start"]),s.get("ease","both")))
            w=look(v[:3],v[3:6]); g=s.get("handheld",0)
            if g: w=w@Matrix.Rotation(math.radians(hand(f,g,1)),4,"X")@Matrix.Rotation(math.radians(hand(f,g,2.3)),4,"Y")@Matrix.Rotation(math.radians(hand(f,g,4.2)*.4),4,"Z")
            M.append((Matrix.Translation(v[:3])@w,v[6],s.get("focus_m") or (Vector(v[3:6])-Vector(v[:3])).length))
    else: bad.append(f"{n}: no camera"); continue
    rows=[]
    for w,l,d in M:   # Unreal: centimetres, Y flipped, X forward, Z up
        e=w.translation; f=-w.col[2].xyz; u=w.col[1].xyz; f=(f.x,-f.y,f.z); u=(u.x,-u.y,u.z); y=math.atan2(f[1],f[0]); q=math.atan2(f[2],math.hypot(f[0],f[1]))
        r=math.atan2(-u[0]*math.sin(y)+u[1]*math.cos(y),-u[0]*math.sin(q)*math.cos(y)-u[1]*math.sin(q)*math.sin(y)+u[2]*math.cos(q)); v=[e.x*100,-e.y*100,e.z*100,math.degrees(r),math.degrees(q),math.degrees(y),l,d*100]
        if rows:
            for k in (3,4,5): v[k]+=360*round((rows[-1][k]-v[k])/360)
        rows.append(v)
    # movement checks: walls, clearance, whip speed, jolts
    dg=bpy.context.evaluated_depsgraph_get(); E=[w.translation for w,_,_ in M]; G=[(w.col[2].xyz) for w,_,_ in M]
    sp=[(y-x).length*FPS for x,y in zip(E,E[1:])]; an=[math.degrees(x.angle(y,0))*FPS for x,y in zip(G,G[1:])]
    for i,(x,y) in enumerate(zip(E,E[1:])):
        d=y-x
        if d.length>1e-6 and SC.ray_cast(dg,x,d.normalized(),distance=d.length)[0]: bad.append(f"{n}: camera passes through geometry at frame {s['start']+i}"); break
    for i,x in enumerate(E):
        h=next((o for v in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)) for ok,_,_,_,o,_ in [SC.ray_cast(dg,x,Vector(v),distance=s.get("clearance_m",.15))] if ok),None)
        if h: bad.append(f"{n}: camera is too close to {h.name} at frame {s['start']+i}"); break
    if an and max(an)>s.get("max_turn",60): bad.append(f"{n}: camera turns {max(an):.0f} deg/s; slow it or set max_turn on purpose")
    for nm,v,lim in (("moves",sp,max(.6,.35*max(sp or [0]))),("turns",an,max(4,.35*max(an or [0])))):
        j=max((abs(y-x) for x,y in zip(v,v[1:])),default=0)
        if j>lim: bad.append(f"{n}: camera {nm} with a jolt; smooth the keys")
    ext=lambda x,y:[[p0+(p0-p1)*i for p0,p1 in zip(x,y)] for i in range(1,H+1)]
    hd=(ext(rows[0],rows[1])[::-1]+rows+ext(rows[-1],rows[-2])) if len(rows)>1 else [rows[0]]*(2*H+1)   # handles keep motion blur right on the first and last frame
    for v in hd: v[6]=max(4,v[6]); v[7]=max(10,v[7])
    shots.append(dict(id=n,level=LV[s["env"]],start=s["start"],end=s["end"],pre=H,fstop=s.get("fstop",5.6),rows=hd)); print(f"CAM_ {n} {len(rows)} frames, {rows[0][6]:.0f}-{rows[-1][6]:.0f} mm, up to {max(sp or [0]):.1f} m/s and {max(an or [0]):.0f} deg/s")
    SC.frame_set(s["start"])
    for t,i in (("first",0),("mid",len(M)//2),("last",len(M)-1)): SC.frame_set(s["start"]+i); still(f"{n}_{t}",M[i][0],M[i][1])
json.dump(dict(film=J["title"],fps=FPS,shots=shots),open(O+"/cameras.json","w")); json.dump(LM,open(O+"/landmarks.json","w"))
for b in bad: print("CAM_ FAULT",b)
print("CAM_",len(shots),"cameras","FAILED" if bad else "ok"); sys.stdout.flush(); os._exit(bool(bad))
