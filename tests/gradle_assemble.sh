#!/bin/sh
# Builds the reconstruction (assembleDebug, both flavours) in a PRIVATE COPY, so the source repository is
# never written to. Exit 77 (ctest "Skipped") when there is no Android SDK.
# usage: gradle_assemble.sh <src-samsung-clock-reversed> <workdir> <android-sdk-dir> <ON|OFF offline>
set -eu
src=$1; work=$2; sdk=$3; offline=${4:-OFF}
if [ ! -d "$sdk/platforms" ]; then
  echo "No Android SDK at '$sdk' (pass -DCSR_ANDROID_SDK=/path/to/Sdk): skipped"
  exit 77
fi
rm -rf "$work"; mkdir -p "$work"
cp -a "$src/reconstruction/." "$work/"
printf 'sdk.dir=%s\n' "$sdk" > "$work/local.properties"
flag=""; [ "$offline" = ON ] && flag="--offline"
cd "$work"
sh ./gradlew $flag -q assembleDebug
for f in standard samsungclock; do
  test -s "app/build/outputs/apk/$f/debug/app-$f-debug.apk" || { echo "missing apk for flavour $f"; exit 1; }
done
echo "OK: standard and samsungclock debug APKs built"
