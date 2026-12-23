#!/usr/bin/env python3
import os, json, ssl, sqlite3, time, urllib.request, certifi

WF_TOKEN      = os.environ["WF_TOKEN"]
COLLECTION_ID = os.environ["WF_COLLECTION_ID"]
FIELD_SLUG    = os.environ["WF_FIELD_SLUG"]
ctx = ssl.create_default_context(cafile=certifi.where())

def api(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req  = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {WF_TOKEN}", "accept": "application/json",
        "content-type": "application/json"})
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.load(r)

con      = sqlite3.connect("gallery.db")
item_ids = [r[0] for r in con.execute("""SELECT DISTINCT item_id FROM gallery_images
    WHERE generated_alt IS NOT NULL AND generated_alt!='' AND pushed=0""")]
print(f"{len(item_ids)} items to update")

for item_id in item_ids:
    amap = {fid: alt for fid, alt in con.execute("""SELECT file_id, generated_alt
        FROM gallery_images WHERE item_id=? AND generated_alt IS NOT NULL
        AND generated_alt!=''""", (item_id,))}
    it       = api("GET", f"https://api.webflow.com/v2/collections/{COLLECTION_ID}/items/{item_id}")
    existing = it["fieldData"].get(FIELD_SLUG) or []
    # CRITICAL: spread each existing image (keep fileId+url+order), override ONLY alt
    new_images = [{**img, "alt": amap.get(img["fileId"], img.get("alt", ""))} for img in existing]
    api("PATCH", f"https://api.webflow.com/v2/collections/{COLLECTION_ID}/items/{item_id}",
        {"fieldData": {FIELD_SLUG: new_images}})
    con.execute("UPDATE gallery_images SET pushed=1 WHERE item_id=?", (item_id,))
    con.commit()
    print(f"  pushed {item_id}  ({len(new_images)} images)")
    time.sleep(0.5)
con.close()
