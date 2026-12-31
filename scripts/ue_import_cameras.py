"""Run through ue.sh. CAM_JSON = cameras.json from blender_cameras.py. FILM_NAME = middle of the sequence names (default Film: LS_Film_S01).
Makes or updates one sequence per shot with the exact Blender camera. In an existing sequence only the camera and its cut are replaced; other animation stays. Every key is read back and compared."""
import unreal,os,json,re
J=json.load(open(os.environ["CAM_JSON"])); G=os.environ.get("FILM_CINE","/Game/Film/Cinematics"); N=re.sub(r"\W+","",os.environ.get("FILM_NAME","Film")); EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools()
LE=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); AS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); FN=unreal.FrameNumber; DR=unreal.MovieSceneTimeUnit.DISPLAY_RATE; LIN=unreal.MovieSceneKeyInterpolation.LINEAR; bad=[]
def free(z): z.set_start_frame_bounded(False); z.set_end_frame_bounded(False); return z
def keys(c,v,f0): [c.add_key(FN(f0+i),float(x),0.,DR,LIN) for i,x in enumerate(v)]
def same(c,v,f0,what):
    k=c.get_keys()
    if len(k)!=len(v) or any(abs(q.get_value()-x)>max(.01,1e-5*abs(x)) or q.get_time(DR).frame_number.value!=f0+i for i,(q,x) in enumerate(zip(k,v))): bad.append(what)
for lv in dict.fromkeys(s["level"] for s in J["shots"]):
    if not EAL.does_asset_exist(lv): raise RuntimeError("import the map first: "+lv)
    LE.load_level(lv)
    for s in (s for s in J["shots"] if s["level"]==lv):
        n="CAM_"+s["id"]; R=s["rows"]; f0=s["start"]-s["pre"]
        for a in AS.get_all_level_actors():
            if a.actor_has_tag("BlenderCamera") and a.get_actor_label()==n: AS.destroy_actor(a)
        a=AS.spawn_actor_from_class(unreal.CineCameraActor,unreal.Vector(*R[s["pre"]][:3])); a.set_actor_label(n); a.tags=[unreal.Name("BlenderCamera")]; a.set_folder_path("BlenderCameras"); c=a.get_cine_camera_component()
        f=c.get_editor_property("filmback"); f.sensor_width=36.; f.sensor_height=20.25; c.set_editor_property("filmback",f); l=c.get_editor_property("lens_settings"); l.min_focal_length=4; l.max_focal_length=1000; l.min_f_stop=.7; l.max_f_stop=32; c.set_editor_property("lens_settings",l); c.set_editor_property("current_aperture",s["fstop"]); c.set_editor_property("current_focal_length",R[s["pre"]][6])
        p=f"{G}/LS_{N}_{s['id']}"; q=EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(p.split("/")[-1],G,unreal.LevelSequence,unreal.LevelSequenceFactoryNew())
        for b in list(q.get_bindings()):
            if str(b.get_name())==n or str(b.get_display_name())==n: [x.remove() for x in b.get_child_possessables()]; b.remove()
        for t in list(q.get_tracks()):
            if isinstance(t,unreal.MovieSceneCameraCutTrack): q.remove_track(t)
        q.set_display_rate(unreal.FrameRate(J["fps"],1)); q.set_playback_start(s["start"]); q.set_playback_end(s["end"]+1); b=q.add_possessable(a); b.set_display_name(n)
        z=free(b.add_track(unreal.MovieScene3DTransformTrack).add_section()); C=z.get_all_channels()
        for k in range(6): v=[r[k] for r in R]; keys(C[k],v,f0); same(C[k],v,f0,f"{n} channel {k}")
        for k in range(3): C[6+k].set_default(1.)
        cb=q.add_possessable(c)
        for path,k in (("CurrentFocalLength",6),("FocusSettings.ManualFocusDistance",7)): t=cb.add_track(unreal.MovieSceneFloatTrack); t.set_property_name_and_path(path.split(".")[-1],path); h=free(t.add_section()).get_all_channels()[0]; v=[r[k] for r in R]; keys(h,v,f0); same(h,v,f0,f"{n} {path}")
        z=q.add_track(unreal.MovieSceneCameraCutTrack).add_section(); z.set_range(f0,s["end"]+1+s["pre"]); i=unreal.MovieSceneObjectBindingID(); i.set_editor_property("guid",b.get_id()); z.set_camera_binding_id(i); EAL.save_loaded_asset(q,False); print("FILM_ camera",p,s["start"],s["end"])
    LE.save_current_level()
if bad: raise RuntimeError("camera keys differ from Blender: "+str(bad[:5]))
print("FILM_ cameras ok",len(J["shots"]))
