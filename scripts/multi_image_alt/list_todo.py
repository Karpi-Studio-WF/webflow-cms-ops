#!/usr/bin/env python3
# Lists images still needing a caption, with their local file path, for Claude to view.
import os, sqlite3
OUT = "binaries"
con = sqlite3.connect("gallery.db")
rows = con.execute("""SELECT file_id,item_name,position FROM gallery_images
                      WHERE generated_alt IS NULL OR generated_alt=''
                      ORDER BY item_slug,position""").fetchall()
con.close()
for file_id, name, pos in rows:
    files = [f for f in os.listdir(OUT) if f.startswith(file_id + ".")] if os.path.isdir(OUT) else []
    path  = os.path.join(OUT, files[0]) if files else "(not downloaded)"
    print(f"{file_id}\t{pos}\t{name}\t{path}")
