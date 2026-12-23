# Multi-image alt text scripts

Runnable files for `references/multi-image-alt-text.md`. Read that document first: it covers setup, scopes, safety, rollback and troubleshooting.

Captions come from Claude viewing the downloaded images and writing `captions.json`, so no Anthropic API key is needed. For API captioning, use `2b_caption.py` from the reference document instead.

Copy this folder to a private working folder outside the repo and run it there. The scripts write client data (`gallery.db`, `binaries/`, `captions.json`, `report.md`, `report.csv`) into the current folder.

| Order | Script | What it does |
|---|---|---|
| 1 | `1_pull.py` | Reads the field into `gallery.db` and snapshots the original values |
| 2 | `2a_download.py` | Downloads the images to `binaries/` |
| 3 | `list_todo.py` | Lists images still needing a caption, with their file path |
| 4 | `2b_load_captions.py` | Loads `captions.json` (`{"file_id": "alt text"}`) into the database |
| 5 | `3_report.py` | Writes `report.md` and `report.csv` for human review |
| 6 | `3b_import_edits.py` | Only if `report.csv` was edited: imports the edits |
| 7 | `4_push.py` | Writes to Webflow. Changes only `alt`. Run after approval |
| 8 | `5_publish.py` | Publishes the changed items, except drafts. Run after approval |
