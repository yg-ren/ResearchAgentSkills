#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob

# Same discovery rule as plot.sh: top-level *.out.xml in ../<fit>, skip ../plot.
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
: "${LF:?Set LF to the directory containing find_poles}"
finder="${LF%/}/find_poles"
[[ -x "$finder" ]] || { echo "Cannot execute: $finder" >&2; exit 1; }
[[ -f ini/poles_generic.ini.xml ]] || {
    echo "Missing ini/poles_generic.ini.xml" >&2; exit 1;
}
mkdir -p fit_out/poles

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
    cp -- "$source" fit_out/poles/
done

for source in "${sources[@]}"; do
    name="${source##*/}"
    fit="${name%.out.xml}"
    echo "Finding poles for $fit"
    replacement="${fit//\\/\\\\}"
    replacement="${replacement//&/\\&}"
    replacement="${replacement//|/\\|}"
    sed -e "s|fit_best_minimum|$replacement|g" \
        -e "s|out_name|$replacement|g" \
        ini/poles_generic.ini.xml > fit_out/poles/poles_generic_run.ini.xml
    ( cd fit_out/poles && "$finder" poles_generic_run.ini.xml )
done
