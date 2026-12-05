# Download the BEA workbook this dataset is built from into archive/, unchanged.
#   python3 scripts/fetch.py        (standard library only)
#
# BEA publishes every NIPA underlying-detail table for Section 2 (personal income
# and outlays) in one workbook, Section2All_xls.xlsx, at
# https://apps.bea.gov/national/Release/XLS/Underlying/. It always holds the latest
# vintage. Sheets used: U20405-A and U20405-M (Table 2.4.5U, annual and monthly)
# and U20406-A (Table 2.4.6U, chained dollars). The sheets keep BEA's indentation,
# which is how the build recovers each line's parent.

import hashlib, json, os, sys, urllib.request
from datetime import date

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ARCHIVE = os.path.join(ROOT, "archive")
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
FILES = ["https://apps.bea.gov/national/Release/XLS/Underlying/Section2All_xls.xlsx"]

out = {"retrieved": date.today().isoformat(), "files": []}
for url in FILES:
    name = url.rsplit("/", 1)[1]
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as res:
        buf = res.read()
        last_modified = res.headers.get("Last-Modified")
    if len(buf) < 1_000_000 or buf[:2] != b"PK":
        sys.exit(f"{name}: unexpected response ({len(buf)} bytes)")
    with open(os.path.join(ARCHIVE, name), "wb") as f:
        f.write(buf)
    sha256 = hashlib.sha256(buf).hexdigest()
    out["files"].append({"name": name, "url": url, "bytes": len(buf), "lastModified": last_modified, "sha256": sha256})
    print(f"{name}  {len(buf)} bytes  last-modified {last_modified}  sha256 {sha256}")

with open(os.path.join(ARCHIVE, "sources.json"), "w") as f:
    json.dump(out, f, indent=2)
    f.write("\n")
