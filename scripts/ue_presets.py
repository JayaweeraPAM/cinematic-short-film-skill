"""Make the Movie Render Queue presets. Run through ue.sh. Existing presets are left alone unless FILM_FORCE=1.
FILM_CINE = asset folder (default /Game/Film/Cinematics), FILM_ROOT = folder that gets renders/ (default: current folder)."""
import unreal,os
EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); G=os.environ.get("FILM_CINE","/Game/Film/Cinematics"); R=os.environ.get("FILM_ROOT",os.getcwd()).replace("\\","/")
def preset(n,ts,w,h,extra={}):
    if EAL.does_asset_exist(f"{G}/{n}"):
        if os.environ.get("FILM_FORCE")!="1": print("FILM_ kept",n); return
        EAL.delete_asset(f"{G}/{n}")
    c=AT.create_asset(n,G,unreal.MoviePipelinePrimaryConfig,None); F=c.find_or_add_setting_by_class; o=F(unreal.MoviePipelineOutputSetting)
    o.output_directory=unreal.DirectoryPath(f"{R}/renders/{n}/{{sequence_name}}"); o.file_name_format="{sequence_name}.{frame_number}"; o.output_resolution=unreal.IntPoint(w,h); o.zero_pad_frame_numbers=4; o.override_existing_output=True; o.use_custom_frame_rate=True; o.output_frame_rate=unreal.FrameRate(24,1)
    F(unreal.MoviePipelineDeferredPassBase); F(unreal.MoviePipelineImageSequenceOutput_EXR).compression=unreal.EXRCompressionFormat.ZIP
    a=F(unreal.MoviePipelineAntiAliasingSetting); a.spatial_sample_count=1; a.temporal_sample_count=ts; a.override_anti_aliasing=True; a.anti_aliasing_method=unreal.AntiAliasingMethod.AAM_TSR; a.engine_warm_up_count=32; a.render_warm_up_count=32; a.render_warm_up_frames=True
    F(unreal.MoviePipelineColorSetting).disable_tone_curve=True; v=F(unreal.MoviePipelineConsoleVariableSetting)
    for k,x in extra.items(): v.add_or_update_console_variable(k,x)
    EAL.save_loaded_asset(c,False); print("FILM_ made",n,w,h,"samples",ts,"->",o.output_directory.path)
preset("MRQ_Preview",2,960,540); preset("MRQ_4K",8,3840,2160); preset("MRQ_4K_Hero",16,3840,2160)
preset("MRQ_4K_Tunnel",16,3840,2160,{"r.Shadow.Virtual.ResolutionLodBiasDirectional":1.5,"r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving":1.5})
