#!/usr/bin/env python3
import sqlite3, csv

con  = sqlite3.connect("gallery.db")
rows = con.execute("""SELECT item_name,item_slug,position,file_id,url,generated_alt
                      FROM gallery_images ORDER BY item_slug,position""").fetchall()
con.close()

with open("report.md", "w") as f:
    f.write("# Alt-text review\n\n| Item | Pos | File | Proposed alt | Len |\n|---|--:|---|---|--:|\n")
    for name, slug, pos, fid, url, alt in rows:
        fn = url.rsplit("/", 1)[-1][:28]
        f.write(f"| {name} | {pos} | {fn} | {alt or ''} | {len(alt or '')} |\n")

with open("report.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["file_id","item_name","position","proposed_alt"])
    for name, slug, pos, fid, url, alt in rows:
        w.writerow([fid, name, pos, alt or ""])

print(f"Wrote report.md and report.csv ({len(rows)} rows)")
