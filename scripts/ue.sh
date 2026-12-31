#!/bin/bash
# ue.sh script.py : run one headless Unreal Python job. Needs UPROJECT (Windows path); UE defaults to the standard Epic Games folder. Python output lines starting with FILM_ are shown.
export MSYS_NO_PATHCONV=1; : "${UPROJECT:?set UPROJECT to the .uproject path}"; UE="${UE:-/c/Program Files/Epic Games/UE_5.9}"; mkdir -p build/logs
export FILM_ROOT="${FILM_ROOT:-$(pwd -W)}"; N=$(basename "$1" .py); L="$(pwd -W)/build/logs/$N.txt"; F="$(cd "$(dirname "$1")" && pwd -W)/$(basename "$1")"
"$UE/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$UPROJECT" -run=pythonscript -script="$F" -unattended -nosplash -nopause -AllowCommandletRendering -abslog="$L" >/dev/null 2>&1; X=$?
grep -aE "FILM_|LogPython: Error|Traceback|error X|Failed to compile" "$L" | cut -c1-400 | head -60; echo "exit $X, log $L"; exit $X
