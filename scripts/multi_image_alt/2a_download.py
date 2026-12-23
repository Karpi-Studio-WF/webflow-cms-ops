#!/usr/bin/env python3
import os, ssl, sqlite3, urllib.request, certifi

DB, OUT = "gallery.db", "binaries"
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context(cafile=certifi.where())

def ext_of(head):
    h = head.hex()
    if h.startswith("ffd8ff"):   return "jpg"
    if h.startswith("89504e47"): return "png"
    if h.startswith("52494646"): return "webp"
    if "66747970" in h and "617669" in h: return "avif"
    return "bin"

con  = sqlite3.connect(DB)
rows = con.execute("SELECT file_id,url,item_slug,position FROM gallery_images ORDER BY item_slug,position").fetchall()
con.close()

summary = {}
for file_id, url, slug, pos in rows:
    existing = [f for f in os.listdir(OUT) if f.startswith(file_id + ".")]
    if existing:
        path = os.path.join(OUT, existing[0])
    else:
        req  = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, context=ctx, timeout=90).read()
        path = os.path.join(OUT, f"{file_id}.{ext_of(data[:16])}")
        open(path, "wb").write(data)
    e = path.rsplit(".", 1)[-1]
    summary[e] = summary.get(e, 0) + 1
    print(f"{slug:<42} pos{pos}  {e:>4}  {os.path.getsize(path)//1024:>5} KB")
print("Formats:", summary, "| files:", len(os.listdir(OUT)))
