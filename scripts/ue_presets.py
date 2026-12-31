"""Make the Movie Render Queue presets. Run through ue.sh. FILM_FPS = frame rate (default 24), FILM_QUALITY = 1080p, 1440p or 4k (default 4k).
Existing presets with the right size and rate are left alone unless FILM_FORCE=1.
FILM_CINE = asset folder (default /Game/Film/Cinematics), FILM_ROOT = folder that gets renders/ (default: current folder)."""
import unreal,os
EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); G=os.environ.get("FILM_CINE","/Game/Film/Cinematics"); R=os.environ.get("FILM_ROOT",os.getcwd()).replace("\\","/")
FPS=int(os.environ.get("FILM_FPS","24")); Q=os.environ.get("FILM_QUALITY","4k").lower(); W,H={"1080p":(1920,1080),"1440p":(2560,1440),"4k":(3840,2160)}[Q]; Q=Q.upper()
def preset(n,ts,w,h,extra={}):
    if EAL.does_asset_exist(f"{G}/{n}"):
        o=EAL.load_asset(f"{G}/{n}").find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        if os.environ.get("FILM_FORCE")!="1" and (o.output_resolution.x,o.output_resolution.y,o.output_frame_rate.numerator)==(w,h,FPS): print("FILM_ kept",n); return
    p=f"{G}/{n}"; c=EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,G,unreal.MoviePipelinePrimaryConfig,None)   # changed in place: deleting and remaking fails in one session
    F=c.find_or_add_setting_by_class; o=F(unreal.MoviePipelineOutputSetting)
    o.output_directory=unreal.DirectoryPath(f"{R}/renders/{n}/{{sequence_name}}"); o.file_name_format="{sequence_name}.{frame_number}"; o.output_resolution=unreal.IntPoint(w,h); o.zero_pad_frame_numbers=4; o.override_existing_output=True; o.use_custom_frame_rate=True; o.output_frame_rate=unreal.FrameRate(FPS,1)
    F(unreal.MoviePipelineDeferredPassBase); F(unreal.MoviePipelineImageSequenceOutput_EXR).compression=unreal.EXRCompressionFormat.ZIP
    a=F(unreal.MoviePipelineAntiAliasingSetting); a.spatial_sample_count=1; a.temporal_sample_count=ts; a.override_anti_aliasing=True; a.anti_aliasing_method=unreal.AntiAliasingMethod.AAM_TSR; a.engine_warm_up_count=32; a.render_warm_up_count=32; a.render_warm_up_frames=True
    F(unreal.MoviePipelineColorSetting).disable_tone_curve=True; v=F(unreal.MoviePipelineConsoleVariableSetting)
    for k,x in extra.items(): v.add_or_update_console_variable(k,x)
    EAL.save_loaded_asset(c,False); print("FILM_ made",n,w,h,FPS,"fps","samples",ts,"->",o.output_directory.path)
preset("MRQ_Preview",2,960,540); preset("MRQ_"+Q,8,W,H); preset("MRQ_"+Q+"_Hero",16,W,H)
preset("MRQ_"+Q+"_Tunnel",16,W,H,{"r.Shadow.Virtual.ResolutionLodBiasDirectional":1.5,"r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving":1.5})
