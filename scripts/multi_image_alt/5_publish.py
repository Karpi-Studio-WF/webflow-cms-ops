#!/usr/bin/env python3
import os, json, ssl, sqlite3, urllib.request, certifi

WF_TOKEN      = os.environ["WF_TOKEN"]
COLLECTION_ID = os.environ["WF_COLLECTION_ID"]
ctx = ssl.create_default_context(cafile=certifi.where())

con = sqlite3.connect("gallery.db")
# publish only NON-draft items (Webflow won't publish drafts)
ids = [r[0] for r in con.execute("""SELECT DISTINCT g.item_id FROM gallery_images g
    JOIN item_snapshot s ON s.item_id=g.item_id
    WHERE g.pushed=1 AND s.is_draft=0""")]
drafts = [r[0] for r in con.execute("""SELECT DISTINCT g.item_id FROM gallery_images g
    JOIN item_snapshot s ON s.item_id=g.item_id
    WHERE g.pushed=1 AND s.is_draft=1""")]
con.close()

if ids:
    req = urllib.request.Request(
        f"https://api.webflow.com/v2/collections/{COLLECTION_ID}/items/publish",
        data=json.dumps({"itemIds": ids}).encode(), method="POST",
        headers={"Authorization": f"Bearer {WF_TOKEN}", "accept": "application/json",
                 "content-type": "application/json"})
    print(json.loads(urllib.request.urlopen(req, context=ctx, timeout=60).read().decode()))
print(f"Published {len(ids)} items.")
if drafts:
    print(f"NOTE: {len(drafts)} draft item(s) had alt saved but were NOT published "
          f"(they're drafts). Publish them from the Webflow editor if wanted.")
