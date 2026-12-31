"""Run through ue.sh. MAP_DIR = blender_export output, MAP_LEVEL = level to create or update (e.g. /Game/Film/Maps/L_Coast), MAP_NANITE=0 to switch Nanite off.
Replaces only actors tagged BlenderMap, so lights, cameras and effects stay. Checks every placement against Blender."""
import unreal,os,json,glob
D=os.environ["MAP_DIR"].replace("\\","/"); LV=os.environ["MAP_LEVEL"]; G="/Game/Film/Map/"+LV.split("/")[-1]; EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools()
T=[]
for f in sorted(glob.glob(D+"/SM_*.fbx")):
    n=os.path.basename(f)[:-4]; t=unreal.AssetImportTask(); t.filename=f.replace("\\","/"); t.destination_path=f"{G}/{n}"; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=True
    o=unreal.FbxImportUI(); o.import_materials=False; o.import_textures=False; o.import_as_skeletal=False; o.import_animations=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH; d=o.static_mesh_import_data; d.combine_meshes=True; d.auto_generate_collision=False; d.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; t.options=o; T.append(t)
AT.import_asset_tasks(T); M={}
for t in T:
    m=next((a for a in map(EAL.load_asset,EAL.list_assets(t.destination_path,recursive=True)) if isinstance(a,unreal.StaticMesh)),None)
    if not m: raise RuntimeError("no mesh imported for "+t.destination_name)
    s=m.get_editor_property("nanite_settings"); s.enabled=os.environ.get("MAP_NANITE","1")=="1"; m.set_editor_property("nanite_settings",s); EAL.save_loaded_asset(m,False); M[t.destination_name]=m
LE=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); AS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LE.load_level(LV) if EAL.does_asset_exist(LV) else LE.new_level(LV)
for a in AS.get_all_level_actors():
    if a.actor_has_tag("BlenderMap"): AS.destroy_actor(a)
bad=[]; L=json.load(open(D+"/layout.json"))
for q in L:
    a=AS.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*q["loc"])); a.static_mesh_component.set_static_mesh(M[q["mesh"]]); a.set_actor_transform(unreal.Transform(unreal.Vector(*q["loc"]),unreal.Quat(*q["quat"]).rotator(),unreal.Vector(*q["scale"])),False,False); a.set_actor_label(q["name"]); a.tags=[unreal.Name("BlenderMap")]; a.set_folder_path("BlenderMap")
    # compare the true size: mesh corners through the actor transform always contain Blender's exact box
    b=M[q["mesh"]].get_bounding_box(); X=a.get_actor_transform(); c=[X.transform_location(unreal.Vector(x,y,z)) for x in (b.min.x,b.max.x) for y in (b.min.y,b.max.y) for z in (b.min.z,b.max.z)]
    lo=[min(getattr(p,k) for p in c) for k in "xyz"]; hi=[max(getattr(p,k) for p in c) for k in "xyz"]; tol=max(1.,.002*max(h-l for h,l in zip(q["max"],q["min"]))); r=unreal.Quat(*q["quat"]).rotator(); ax=all(abs(v/90-round(v/90))<1e-3 for v in (r.roll,r.pitch,r.yaw))
    if any(l>m+tol or h<n-tol or (ax and (abs(l-m)>tol or abs(h-n)>tol)) for l,h,m,n in zip(lo,hi,q["min"],q["max"])): bad.append((q["name"],[round(v) for v in lo+hi],[round(v) for v in q["min"]+q["max"]]))
if bad: print("FILM_ MISMATCH",len(bad),bad[:5]); raise RuntimeError("map does not match Blender; level not saved")
LE.save_current_level(); print("FILM_ map ok",LV,"meshes",len(M),"placed",len(L)); print("FILM_ slots",sorted({str(s.material_slot_name) for m in M.values() for s in m.static_materials}))
