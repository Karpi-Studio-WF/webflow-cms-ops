#!/usr/bin/env python3
# Only if you edited report.csv: pull the edited proposed_alt values back into the DB.
import sqlite3, csv
con = sqlite3.connect("gallery.db")
for row in csv.DictReader(open("report.csv")):
    con.execute("UPDATE gallery_images SET generated_alt=? WHERE file_id=?",
                (row["proposed_alt"].strip(), row["file_id"]))
con.commit(); con.close(); print("edits imported")
