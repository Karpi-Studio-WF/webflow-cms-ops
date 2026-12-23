#!/usr/bin/env python3
import os, json, ssl, sqlite3, time, urllib.request, certifi

WF_TOKEN      = os.environ["WF_TOKEN"]
COLLECTION_ID = os.environ["WF_COLLECTION_ID"]
FIELD_SLUG    = os.environ["WF_FIELD_SLUG"]
HERO_SLUG     = os.environ.get("WF_HERO_SLUG", "image")
DB            = "gallery.db"
BASE          = f"https://api.webflow.com/v2/collections/{COLLECTION_ID}/items"
ctx = ssl.create_default_context(cafile=certifi.where())

def api_get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {WF_TOKEN}",
                                               "accept": "application/json"})
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.load(r)

items, offset = [], 0
while True:
    data  = api_get(f"{BASE}?limit=100&offset={offset}")
    batch = data.get("items", [])
    items.extend(batch)
    total = data.get("pagination", {}).get("total", len(items))
    offset += len(batch)
    if offset >= total or not batch:
        break
    time.sleep(0.5)

con = sqlite3.connect(DB)
con.execute("""CREATE TABLE IF NOT EXISTS gallery_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT, item_slug TEXT, item_name TEXT,
    position INTEGER, file_id TEXT, url TEXT,
    current_alt TEXT, generated_alt TEXT, pushed INTEGER DEFAULT 0,
    UNIQUE(item_id, file_id))""")
con.execute("""CREATE TABLE IF NOT EXISTS item_snapshot (
    item_id TEXT PRIMARY KEY, item_slug TEXT, item_name TEXT,
    is_draft INTEGER, raw_other_images TEXT, raw_hero TEXT)""")

rows = items_with = 0
for it in items:
    fd   = it.get("fieldData", {})
    imgs = fd.get(FIELD_SLUG)
    if not imgs:
        continue
    items_with += 1
    con.execute("INSERT OR REPLACE INTO item_snapshot VALUES (?,?,?,?,?,?)",
                (it["id"], fd.get("slug"), fd.get("name"),
                 1 if it.get("isDraft") else 0,
                 json.dumps(imgs), json.dumps(fd.get(HERO_SLUG))))
    for pos, img in enumerate(imgs):
        con.execute("""INSERT OR IGNORE INTO gallery_images
            (item_id,item_slug,item_name,position,file_id,url,current_alt)
            VALUES (?,?,?,?,?,?,?)""",
            (it["id"], fd.get("slug"), fd.get("name"), pos,
             img.get("fileId"), img.get("url"), img.get("alt")))
        rows += 1
con.commit()
print(f"Items fetched: {len(items)} | with '{FIELD_SLUG}': {items_with} | image rows: {rows}")
for r in con.execute("""SELECT item_name, COUNT(*) FROM gallery_images
                        GROUP BY item_id ORDER BY item_name"""):
    print(f"  {r[0]:<40} {r[1]} imgs")
con.close()
