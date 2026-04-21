import sqlite3
import os

db_path = "db.sqlite3"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT id, name, image FROM tours_destination WHERE image IS NOT NULL AND image != ''")
rows = cursor.fetchall()

media_base = "/home/suxrob/Pictures/travelin/media/"

for dest_id, name, img_path in rows:
    full_path = os.path.join(media_base, img_path)
    if not os.path.exists(full_path):
        print(f"Broken image link for {name} ({full_path}). Clearing DB path.")
        cursor.execute("UPDATE tours_destination SET image = '' WHERE id = ?", (dest_id,))

conn.commit()
conn.close()
print("Cleaned up broken image links!")
