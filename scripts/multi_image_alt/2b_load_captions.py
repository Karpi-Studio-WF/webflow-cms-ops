#!/usr/bin/env python3
# Loads captions.json ({file_id: "alt text"}) into the DB.
# Captions are produced by Claude viewing each image directly (no external API).
import json, sqlite3

con  = sqlite3.connect("gallery.db")
caps = json.load(open("captions.json"))
n = 0
for file_id, alt in caps.items():
    cur = con.execute("UPDATE gallery_images SET generated_alt=? WHERE file_id=?",
                      ((alt or "").strip(), file_id))
    n += cur.rowcount
con.commit()
con.close()
print(f"loaded {n} captions from captions.json")
