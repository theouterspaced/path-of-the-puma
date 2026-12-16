#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
engine="${GODOT:-godot}"
for tool in python3 "$engine" flatpak desktop-file-validate sha256sum; do
 command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
umask 022
version=$(sed -n 's/^config\/version="\([^"]*\)"/\1/p' game/project.godot)
[[ "$version" =~ ^[0-9]+[.][0-9]+[.][0-9]+$ ]] || { echo "Invalid project version" >&2; exit 1; }
out="${1:-$root/build/Qosqo-$version-x86_64.flatpak}"
build="$root/build"
id=org.qosqo.Puma
mkdir -p "$build" "$(dirname "$out")"
stage=$(mktemp -d "$build/stage.XXXXX")
echo "Building in $stage"
chmod 755 "$stage"
printf '%s' "$stage" >"$build/latest-stage"
mkdir -p "$stage"/{files/{bin,share/{applications,metainfo,doc/$id}},var}
cat > "$stage/metadata" <<META
[Application]
name=$id
runtime=org.freedesktop.Platform/x86_64/25.08
sdk=org.freedesktop.Sdk/x86_64/25.08
META
# Export to an empty path. A stale executable cannot satisfy a failed build.
export_dir=$(mktemp -d "$build/export.XXXXX")
python3 tools/actor_index.py --check
"$engine" --headless --path game --import >"$build/import.log" 2>&1 || { tail -100 "$build/import.log"; exit 1; }
"$engine" --headless --path game --script ../checks/world.gd >"$build/archive.log" 2>&1 || { tail -100 "$build/archive.log"; exit 1; }
grep -F 'checks with 0 failures' "$build/archive.log"
for check in takeoff trail; do
 "$engine" --headless --path game --script "../checks/$check.gd" >"$build/$check.log" 2>&1 || { tail -100 "$build/$check.log"; exit 1; }
 grep -F '0 failures' "$build/$check.log"
done
"$engine" --headless --path game --export-release Linux "$export_dir/qosqo" >"$build/export.log" 2>&1 || { tail -100 "$build/export.log"; exit 1; }
if grep -E 'ERROR:|SCRIPT ERROR:|Parse Error:' "$build"/{import,archive,takeoff,trail,export}.log; then exit 1; fi
test -s "$export_dir/qosqo"
test -s "$export_dir/qosqo.pck"
printf '%s' "$export_dir" >"$build/latest-export"
install -Dm755 packaging/qosqo "$stage/files/bin/qosqo"
install -Dm755 "$export_dir/qosqo" "$stage/files/libexec/qosqo"
install -Dm644 "$export_dir/qosqo.pck" "$stage/files/libexec/qosqo.pck"
install -Dm644 packaging/$id.desktop "$stage/files/share/applications/$id.desktop"
desktop-file-validate "$stage/files/share/applications/$id.desktop"
install -Dm644 packaging/$id.metainfo.xml "$stage/files/share/metainfo/$id.metainfo.xml"
for n in 128 256 512; do install -Dm644 "packaging/icon$n.png" "$stage/files/share/icons/hicolor/${n}x${n}/apps/$id.png"; done
install -Dm644 packaging/qosqo.svg "$stage/files/share/icons/hicolor/scalable/apps/$id.svg"
install -m644 game/legal/*.txt "$stage/files/share/doc/$id/"
install -Dm644 tools/today.json "$stage/files/share/doc/$id/osm-cusco-2026.json"
install -Dm644 game/data/today.json "$stage/files/share/doc/$id/osm-labels-2026.json"
install -Dm755 packaging/qosqo-check "$stage/files/bin/qosqo-check"
(
 cd "$stage/files"
 index="share/doc/$id/SHA256SUMS"
 find bin libexec share -type f ! -path "$index" -print0 | LC_ALL=C sort -z | xargs -0 sha256sum >"$index"
 chmod 644 "$index"
 sha256sum --check --strict --quiet "$index"
)
flatpak build-finish --command=qosqo --share=ipc --device=dri --device=input --socket=x11 --socket=wayland --socket=pulseaudio "$stage"
(cd "$stage/files" && sha256sum --check --strict --quiet "share/doc/$id/SHA256SUMS")
flatpak build-export --arch=x86_64 "$build/repo" "$stage" stable
flatpak build-bundle --arch=x86_64 --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo "$build/repo" "$out" "$id" stable
sha256sum "$out"
(cd "$(dirname "$out")" && sha256sum -- "$(basename "$out")") > "$out.sha256"
