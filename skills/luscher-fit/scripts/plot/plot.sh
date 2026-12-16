#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob

# Fit folders are discovered from ../ (skip ../plot).  A folder counts as a
# fit only if it has at least one top-level *.out.xml.
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
: "${LF:?Set LF to the directory containing plot_amplitude}"
plotter="${LF%/}/plot_amplitude"
[[ -x "$plotter" ]] || { echo "Cannot execute: $plotter" >&2; exit 1; }
[[ -f ini/plot_generic.Pwave.ini.xml ]] || {
    echo "Missing ini/plot_generic.Pwave.ini.xml" >&2; exit 1;
}
mkdir -p fit_amp

sources=()
seen_names=" "
for dir in ../*/; do
    name="${dir%/}"; name="${name##*/}"
    [[ "$name" == "plot" ]] && continue
    matches=("$dir"*.out.xml)
    ((${#matches[@]})) || continue
    for source in "${matches[@]}"; do
        base="${source##*/}"
        case "$seen_names" in
            *" $base "*) echo "Duplicate output filename: $base; refusing to overwrite one fit with another." >&2
                         exit 1 ;;
        esac
        seen_names="$seen_names$base "
        sources+=("$source")
    done
done
((${#sources[@]})) || { echo "No ../*/ top-level *.out.xml fit outputs found" >&2; exit 1; }

for source in "${sources[@]}"; do
    echo "Copying $source"
    cp -- "$source" fit_amp/
done

for source in "${sources[@]}"; do
    name="${source##*/}"
    fit="${name%.out.xml}"
    echo "Plotting $fit"
    replacement="${fit//\\/\\\\}"
    replacement="${replacement//&/\\&}"
    replacement="${replacement//|/\\|}"
    sed -e "s|fit_best_minimum|$replacement|g" \
        -e "s|out_name|$replacement|g" \
        ini/plot_generic.Pwave.ini.xml > fit_amp/plot_generic_run.Pwave.ini.xml
    ( cd fit_amp && "$plotter" plot_generic_run.Pwave.ini.xml )
done
