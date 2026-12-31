#!/usr/bin/env bash
# Voltkit: one repository for all editions.
#
#   ./voltkit.sh build                  builds Voltkit Core (core/) -> core/build/voltkit-core-<ver>.jar
#   ./voltkit.sh deploy  [edition...]   build + copy the jar and the shared tools into the instances
#   ./voltkit.sh snapshot [edition...]  copies the edition files from the instance into editions/<edition>/
#   ./voltkit.sh restore  <edition>     copies editions/<edition>/ back into the instance (after a git checkout)
#   ./voltkit.sh package [edition...]   release zip from the instance -> dist/Voltkit-<Edition>-<date>.zip
#   ./voltkit.sh export <version> [edition...]  zip to import into a launcher -> dist/Voltkit-<Edition>-<version>.zip
#   ./voltkit.sh technic <version> [edition...] zip for the Technic Launcher -> dist/Voltkit-<Edition>-<version>-technic.zip
#
# Editions: lite, standard, expanded (no edition given = all three). The ATLauncher instances stay the
# place where the pack is played and edited in game; core/ and tools/ are edited only here.
set -euo pipefail
REPO="$(cd "$(dirname "$0")" && pwd)"
INSTANCES="${VOLTKIT_INSTANCES:-/mnt/games/Games/ATLauncher/instances}"
ALL=(lite standard expanded)

instance() {
    case "$1" in
        lite) echo "$INSTANCES/VolkitLite" ;;
        standard) echo "$INSTANCES/Voltkit" ;;
        expanded) echo "$INSTANCES/VoltkitExpanded" ;;
        *) echo "unknown edition: $1 (lite, standard, expanded)" >&2; exit 1 ;;
    esac
}

# shared tools (tools/) each edition uses; everything else in an instance's tools/ is edition-only
shared_tools() {
    case "$1" in
        lite) echo "gen_branding.py gen_logistics_scripts.py gen_loot_tags.py gen_raw_ore_processing.py gen_recipe_dedup.py" ;;
        standard | expanded) echo "fix_ic2_ore_loot.py fix_keybinds.py gen_branding.py gen_chipped_emc.py gen_ic2_emc.py gen_logistics_scripts.py gen_loot_tags.py gen_micromaterials.py gen_raw_ore_processing.py gen_recipe_dedup.py" ;;
    esac
}

# caches and personal files inside the tracked folders (patterns are relative to config/, kubejs/, ...;
# see "Nebalit" in the editions' CLAUDE.md)
EXCLUDES=(
    --exclude=__pycache__/ --exclude='*.pyc'
    # config/
    --exclude=/jei/world/
    --exclude=/roadweaver/structure_cache_overworld.json
    --exclude=/roadarchitect.json
    --exclude=/buildcraft-update-checker.json
    --exclude=/sodium-fingerprint.json
    --exclude=/spark/tmp/ --exclude=/spark/tmp-client/ --exclude=/spark/activity.json
    --exclude=/wover/cached.json
    --exclude=/resourceful-config-web.json
    # kubejs/
    --exclude=/config/web_server.json
)

editions() { if [ $# -eq 0 ]; then echo "${ALL[@]}"; else echo "$@"; fi; }

cmd_build() {
    "$REPO/core/build.sh" >&2
    ls -t "$REPO"/core/build/voltkit-core-*.jar | head -1
}

cmd_deploy() {
    local jar; jar="$(cmd_build)"
    for e in $(editions "$@"); do
        local inst; inst="$(instance "$e")"
        rm -f "$inst"/mods/voltkit-core-*.jar
        cp "$jar" "$inst/mods/"
        mkdir -p "$inst/tools"
        for t in $(shared_tools "$e"); do cp "$REPO/tools/$t" "$inst/tools/$t"; done
        echo "$e: $(basename "$jar") + shared tools -> $inst"
    done
}

cmd_snapshot() {
    for e in $(editions "$@"); do
        local inst dest; inst="$(instance "$e")"; dest="$REPO/editions/$e"
        mkdir -p "$dest"
        local tool_excludes=()
        for t in $(shared_tools "$e"); do tool_excludes+=(--exclude="/$t"); done
        for d in config kubejs defaultconfigs; do
            [ -d "$inst/$d" ] && rsync -a --delete --delete-excluded "${EXCLUDES[@]}" "$inst/$d/" "$dest/$d/"
        done
        [ -d "$inst/tools" ] && rsync -a --delete --delete-excluded "${EXCLUDES[@]}" "${tool_excludes[@]}" "$inst/tools/" "$dest/tools/"
        for f in CLAUDE.md options.txt project_document.md; do
            if [ -f "$inst/$f" ]; then cp "$inst/$f" "$dest/$f"; else rm -f "$dest/$f"; fi
        done
        mkdir -p "$dest/shaderpacks"
        rsync -a --delete --include='*.txt' --exclude='*' "$inst/shaderpacks/" "$dest/shaderpacks/"
        # mod list (jar names) so the history shows mod updates; the jars themselves are not tracked
        (cd "$inst" && ls mods | grep -E '\.jar$'; ls disabledmods 2>/dev/null | sed 's/^/disabled: /') > "$dest/mods.txt"
        echo "$e: $inst -> editions/$e"
    done
    git -C "$REPO" status --short -- editions | head -40
}

cmd_restore() {
    [ $# -eq 1 ] || { echo "restore takes exactly one edition" >&2; exit 1; }
    local inst src; inst="$(instance "$1")"; src="$REPO/editions/$1"
    for d in config kubejs defaultconfigs tools shaderpacks; do
        [ -d "$src/$d" ] && rsync -a "$src/$d/" "$inst/$d/"
    done
    for f in CLAUDE.md options.txt project_document.md; do [ -f "$src/$f" ] && cp "$src/$f" "$inst/$f"; done
    echo "$1: editions/$1 -> $inst (files missing in the repo were left in place)"
}

cmd_package() {
    for e in $(editions "$@"); do
        local name="Voltkit-${e^}-$(date +%F).zip"
        python3 -I "$REPO/release/package.py" "$e" "$(instance "$e")" "$REPO/dist/$name"
    done
}

cmd_export() {
    [ $# -ge 1 ] || { echo "export needs a version, e.g. export 1.0.0 standard" >&2; exit 1; }
    local version="$1"; shift
    for e in $(editions "$@"); do
        python3 "$REPO/release/launcher_pack.py" "$e" "$(instance "$e")" "$version" "$REPO/dist/Voltkit-${e^}-$version.zip"
    done
}

cmd_technic() {
    [ $# -ge 1 ] || { echo "technic needs a version, e.g. technic 1.0.0 standard" >&2; exit 1; }
    local version="$1"; shift
    for e in $(editions "$@"); do
        python3 -I "$REPO/release/technic_pack.py" "$e" "$(instance "$e")" "$REPO/dist/Voltkit-${e^}-$version-technic.zip"
    done
}

case "${1:-}" in
    build) shift; cmd_build "$@" ;;
    deploy) shift; cmd_deploy "$@" ;;
    snapshot) shift; cmd_snapshot "$@" ;;
    restore) shift; cmd_restore "$@" ;;
    package) shift; cmd_package "$@" ;;
    export) shift; cmd_export "$@" ;;
    technic) shift; cmd_technic "$@" ;;
    *) sed -n '2,13p' "$0"; exit 1 ;;
esac
