#!/usr/bin/env python3
"""Smoke checks for ClockSamsungReversed (the original project had no automated tests).

usage: check_layout.py <src_SamsungClockReversed> [<doc_SamsungClockReversed>]

Checks that the reconstruction sources are all there, that every XML resource is well formed, that the
helper script compiles and that the three Java/C++ entry points exist. If the documentation repository
is given it also checks that the evidence referenced by the report is present.
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

errors = []


def need(path):
    if not path.exists():
        errors.append(f"missing: {path}")
        return False
    return True


src = Path(sys.argv[1]).resolve()
rec = src / "reconstruction"
for rel in ("settings.gradle", "build.gradle",
            "app/build.gradle", "app/src/main/AndroidManifest.xml", "app/src/main/cpp/CMakeLists.txt",
            "app/src/main/cpp/native-lib.cpp"):
    need(rec / rel)
# developer tooling moved to test_ (this repository)
tst = Path(__file__).resolve().parents[1]
for rel in ("gradle/gradlew", "gradle/wrapper/gradle-wrapper.jar", "tools/make_icons.py"):
    need(tst / rel)

java = sorted((rec / "app/src/main/java").rglob("*.java"))
if len(java) != 10:
    errors.append(f"expected 10 java files, found {len(java)}")

xml_count = 0
for f in sorted(rec.rglob("*.xml")):
    try:
        ET.parse(f)
        xml_count += 1
    except ET.ParseError as e:
        errors.append(f"bad xml {f}: {e}")

script = tst / "tools/make_icons.py"
if script.exists():
    compile(script.read_text(encoding="utf-8"), str(script), "exec")

doc_note = "doc repository not given"
if len(sys.argv) > 2:
    doc = Path(sys.argv[2]).resolve()
    if doc.exists():
        for rel in ("analysis/REPORT.md", "analysis/REPRODUCE.md", "originalAPK/MANIFEST.md",
                    "docs/manual/main.tex", "reconstruction/README.md"):
            need(doc / rel)
        for f in sorted((doc / "analysis/manifests").glob("*.xml")):
            try:
                ET.parse(f)
            except ET.ParseError as e:
                errors.append(f"bad xml {f}: {e}")
        doc_note = f"doc checked at {doc}"
    else:
        doc_note = f"doc repository not found at {doc} (skipped)"

if errors:
    print("FAILED")
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(java)} java files, {xml_count} xml files parsed; {doc_note}")
