#!/bin/bash
# render.sh SEQUENCE /Game/path/Level PRESET : render one shot in its own process, log GPU memory, retry once if no frames arrive.
export MSYS_NO_PATHCONV=1; : "${UPROJECT:?set UPROJECT to the .uproject path}"; UE="${UE:-/c/Program Files/Epic Games/UE_5.9}"; C="${CINE:-/Game/Film/Cinematics}"; mkdir -p build/logs
S=$1; L="$(pwd -W)/build/logs/render_$S.txt"; V="build/logs/vram_$S.csv"; O="renders/$3/$S"
for try in 1 2; do T0=$(date +%s); touch build/logs/.start
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -l 1 > "$V" & N=$!
"$UE/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$UPROJECT" "$2" -game -LevelSequence="$C/$S.$S" -MoviePipelineConfig="$C/$3.$3" -windowed -resx=640 -resy=360 -nosound -notexturestreaming=0 -unattended -nosplash -NoLoadingScreen -dx12 -abslog="$L" >/dev/null 2>&1; X=$?
kill $N; K=$(find "$O" -name "*.exr" -newer build/logs/.start 2>/dev/null | wc -l)
echo "$S exit $X, $K new frames in $(( $(date +%s)-T0 ))s, peak GPU memory $(sort -n "$V" | tail -1) MiB, disk free $(df -h . | tail -1 | awk '{print $4}')"
grep -aE "error X|Failed to compile|Out of video|DXGI_ERROR|LogMovieRenderPipeline: (Error|Warning)" "$L" | cut -c1-260 | sort | uniq -c | sort -rn | head
[ "$X" -eq 0 ] && [ "$K" -gt 0 ] && exit 0; done; exit 1
