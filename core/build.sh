#!/usr/bin/env bash
# Builds voltkit-core.jar against the libraries ATLauncher already installed for this
# instance (no Gradle, no downloads). NeoForge 1.21.1 runs with Mojang names, so no remapping.
# Usage: ./build.sh            -> build/voltkit-core-<version>.jar
# Compiles against the Standard instance (it has every mod the compat code touches); another one can
# be picked with VOLTKIT_BUILD_INSTANCE=/path/to/instance.
set -euo pipefail
cd "$(dirname "$0")"
INSTANCE="${VOLTKIT_BUILD_INSTANCE:-/mnt/games/Games/ATLauncher/instances/Voltkit}"
LIBS="${ATL_LIBS:-$(cd "$INSTANCE/../../libraries" && pwd)}"
NEO="21.1.268"
VERSION="$(sed -n 's/^version = "\(.*\)"/\1/p' src/main/resources/META-INF/neoforge.mods.toml | head -1)"

MCP="1.21.1-20240808.144430"
# patched classes first, then the Mojang-named vanilla client (the "-srg" name is historical)
CP="$LIBS/net/neoforged/neoforge/$NEO/neoforge-$NEO-client.jar:$LIBS/net/minecraft/client/$MCP/client-$MCP-srg.jar:$LIBS/net/neoforged/neoforge/$NEO/neoforge-$NEO-universal.jar"
CP="$CP:$(python3 -I - "$INSTANCE/instance.json" "$LIBS" <<'PY'
import json, os, sys
d = json.load(open(sys.argv[1])); libs = sys.argv[2]; out = set()
def walk(o):
    if isinstance(o, dict):
        p = o.get("path")
        if isinstance(p, str) and p.endswith(".jar") and os.path.exists(os.path.join(libs, p)):
            out.add(os.path.join(libs, p))
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(d.get("libraries", []))
print(":".join(sorted(out)))
PY
)"

# optional compile-only dependency for compat code
for j in "$INSTANCE"/mods/BuildCraft-Community-Edition-*.jar "$INSTANCE"/mods/logistics-*.jar "$INSTANCE"/mods/Jade-*.jar "$INSTANCE"/mods/ic2-neoforge-*.jar "$INSTANCE"/mods/DistantHorizons-*.jar; do CP="$CP:$j"; done

rm -rf build && mkdir -p build/classes
javac --release 21 -nowarn -proc:none -cp "$CP" -d build/classes $(find src/main/java -name '*.java')
cp -r src/main/resources/. build/classes/
JAR="build/voltkit-core-$VERSION.jar"
(cd build/classes && jar --create --file "../$(basename "$JAR")" .)
echo "Built $JAR"
