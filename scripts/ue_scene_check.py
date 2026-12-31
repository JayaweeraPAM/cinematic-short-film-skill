"""Run through ue.sh. MAP_LEVEL = level to check; SCENE_SUNS = expected directional lights (default 1, 0 for interiors). Changes nothing.
Finds the setup mistakes behind most lighting errors before a render: extra or missing suns, auto exposure, no sky light, baked lights, bare or missing materials."""
import unreal,os,collections
LV=os.environ["MAP_LEVEL"]; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LV); A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); bad=[]; note=[]
of=lambda c:[x for a in A for x in a.get_components_by_class(c)]; on=lambda c:c.get_editor_property("visible") and c.get_editor_property("affects_world")
D=[c for c in of(unreal.DirectionalLightComponent) if on(c)]; want=int(os.environ.get("SCENE_SUNS","1"))
if len(D)!=want: bad.append(f"{len(D)} directional lights, expected {want}")
for c in D:
    if not c.get_editor_property("cast_shadows"): bad.append("the sun casts no shadows")
    if c.get_editor_property("intensity")<=0: bad.append("the sun has no intensity")
K=[c for c in of(unreal.SkyLightComponent) if on(c)]
if len(K)!=1: (bad if want else note).append(f"{len(K)} sky lights, expected 1: shadows will be {'black' if not K else 'too bright'}")
for c in of(unreal.LightComponent):
    if c.get_editor_property("mobility")!=unreal.ComponentMobility.MOVABLE: bad.append(f"{c.get_owner().get_actor_label()}: light is not Movable, so it waits for a bake that never runs")
P=[a for a in A if isinstance(a,unreal.PostProcessVolume) and a.get_editor_property("unbound") and a.get_editor_property("enabled")]; M=unreal.AutoExposureMethod.AEM_MANUAL
if not any(a.get_editor_property("settings").get_editor_property("override_auto_exposure_method") and a.get_editor_property("settings").get_editor_property("auto_exposure_method")==M for a in P): bad.append("exposure is automatic: add an unbound post process volume set to Manual")
if len(P)>1: note.append("more than one unbound post process volume")
miss=collections.Counter()
for a in A:
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.get_editor_property("visible") or a.get_editor_property("hidden"): continue
        if not c.get_editor_property("static_mesh"): miss["no mesh"]+=1; continue
        for m in c.get_materials():
            if not m or m.get_name() in ("WorldGridMaterial","DefaultMaterial","BasicShapeMaterial"): miss[a.get_actor_label()]+=1
flat=set(); small=set(); ML=unreal.MaterialEditingLibrary
for c in of(unreal.StaticMeshComponent):
    for m in c.get_materials():
        if not m or m.get_path_name().startswith("/Engine"): continue
        T=[t for t in ML.get_used_textures(m.get_base_material())] if m.get_base_material() else []
        if isinstance(m,unreal.MaterialInstance): T=[ML.get_material_instance_texture_parameter_value(m,n) for n in ML.get_texture_parameter_names(m)]+T
        T=[t for t in T if isinstance(t,unreal.Texture2D)]
        if len(T)<2: flat.add(m.get_name())
        elif max(max(t.blueprint_get_size_x(),t.blueprint_get_size_y()) for t in T)<2048: small.add(m.get_name())
if flat: note.append(f"plastic risk, fewer than 2 textures: {sorted(flat)[:8]}")
if small: note.append(f"largest texture under 2K, keep away from the camera: {sorted(small)[:8]}")
if miss: bad.append(f"{len(miss)} objects without a real material: {list(miss)[:8]}")
for b in note: print("FILM_ note",b)
for b in bad: print("FILM_ FAULT",b)
print("FILM_ scene",LV,"FAILED" if bad else "ok")
if bad: raise RuntimeError("scene check failed")
