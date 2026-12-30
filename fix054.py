"""The published 0.5.4b change list has four sections for browser-shared.css that belong to another Firefox version.
Mozilla's 162.0.1 file already looks the way they want it, so only the last section (Folio's own styles) is kept."""
import sys
f = "browser/themes/shared/browser-shared.css"
p = sys.argv[1]
lines = open(p, encoding="utf-8", errors="surrogateescape", newline="").read().split("\n")
start = lines.index(f"--- a/{f}")
end = next((i for i in range(start + 2, len(lines)) if lines[i].startswith("--- a/") and lines[i + 1].startswith("+++ b/")), len(lines))
hunks = [i for i in range(start, end) if lines[i].startswith("@@ ")]
assert len(hunks) == 5 and lines[hunks[4]].startswith("@@ -1791,3 +1778,2652 @@"), "not the 0.5.4b list"
lines[hunks[4]] = "@@ -1778,3 +1778,2652 @@"
del lines[hunks[0]:hunks[4]]
open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write("\n".join(lines))
