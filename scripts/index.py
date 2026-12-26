#!/usr/bin/env python3
"""Builds Packages, Packages.gz and Packages.bz2 for the repository and adds
the depiction and icon fields to every package."""
import bz2, gzip, os, re, subprocess, sys

base = os.environ["BASE"].rstrip("/")
os.makedirs("debs", exist_ok=True)
raw = subprocess.run(["dpkg-scanpackages", "-m", "debs", "/dev/null"],
                     capture_output=True, text=True, check=False).stdout

stanzas = [s for s in raw.strip().split("\n\n") if s.strip()]
out = []
for s in stanzas:
    lines = [l for l in s.split("\n")
             if not re.match(r"(Depiction|SileoDepiction|Icon):", l)]
    m = re.search(r"^Package:\s*(\S+)", s, re.M)
    if m:
        pid = m.group(1)
        if os.path.exists(f"depictions/web/{pid}.html"):
            lines.append(f"Depiction: {base}/depictions/web/{pid}.html")
        if os.path.exists(f"depictions/native/{pid}.json"):
            lines.append(f"SileoDepiction: {base}/depictions/native/{pid}.json")
        if os.path.exists("CydiaIcon.png"):
            lines.append(f"Icon: {base}/CydiaIcon.png")
    out.append("\n".join(lines))

data = ("\n\n".join(out) + "\n\n") if out else ""
open("Packages", "w", encoding="utf-8").write(data)
with gzip.open("Packages.gz", "wb") as f:
    f.write(data.encode())
with open("Packages.bz2", "wb") as f:
    f.write(bz2.compress(data.encode()))
print(f"{len(out)} package(s) indexed")
