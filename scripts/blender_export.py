"""blender -b map.blend --python blender_export.py -- OUTDIR
Writes every used mesh once as FBX plus layout.json with all placements in Unreal units (cm, Y flipped). Modifiers are applied. Objects in hidden-from-render state or in collections starting with _ are skipped. The .blend is not saved."""
import bpy,sys,os,json,re,glob
from mathutils import Matrix,Vector
O=os.path.abspath(sys.argv[sys.argv.index("--")+1]); os.makedirs(O,exist_ok=True)
for f in glob.glob(O+"/SM_*.fbx"): os.remove(f)
dg=bpy.context.evaluated_depsgraph_get(); L=[]; seen={}; names=set(); jobs=[]
for i in dg.object_instances:   # includes geometry-node and collection instances
    o=i.object; s=o.original
    if o.type not in {"MESH","CURVE","SURFACE","FONT"} or s.hide_render or any(c.name.startswith("_") for c in s.users_collection) or (i.parent and any(c.name.startswith("_") for c in i.parent.original.users_collection)): continue
    M=i.matrix_world.copy(); lo,q,sc=M.decompose()
    if max(abs(a-b) for r,t in zip(Matrix.LocRotScale(lo,q,sc),M) for a,b in zip(r,t))>1e-3*max(1,max(map(abs,sc))): raise SystemExit(f"sheared object {s.name}: apply its scale first")
    key=(s.data.name if not s.modifiers else s.name)
    if key not in seen:
        me=bpy.data.meshes.new_from_object(o,preserve_all_data_layers=True,depsgraph=dg)
        if not len(me.polygons): bpy.data.meshes.remove(me); continue
        n="SM_"+re.sub(r"\W+","_",key)
        while n.lower() in names: n+="_x"
        names.add(n.lower()); seen[key]=n; jobs.append((n,me))
    me=dict(jobs)[seen[key]]; P=[M@v.co for v in me.vertices]; u=[(p.x*100,-p.y*100,p.z*100) for p in P]
    L.append(dict(name=s.name,mesh=seen[key],loc=[lo.x*100,-lo.y*100,lo.z*100],quat=[-q.x,q.y,-q.z,q.w],scale=list(sc),min=[min(a[k] for a in u) for k in range(3)],max=[max(a[k] for a in u) for k in range(3)]))
S=bpy.data.scenes.new("export"); bpy.context.window.scene=S if bpy.context.window else S
for n,me in jobs:
    o=bpy.data.objects.new(n,me); S.collection.objects.link(o)
    with bpy.context.temp_override(scene=S,view_layer=S.view_layers[0]):
        for x in S.objects: x.select_set(x is o,view_layer=S.view_layers[0])
        S.view_layers[0].objects.active=o
        bpy.ops.export_scene.fbx(filepath=f"{O}/{n}.fbx",use_selection=True,object_types={"MESH"},mesh_smooth_type="FACE",use_tspace=False,add_leaf_bones=False,bake_anim=False,path_mode="STRIP")
json.dump(L,open(O+"/layout.json","w")); print("MAP_ meshes",len(jobs),"placements",len(L))
