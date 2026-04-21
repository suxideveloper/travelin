import sqlite3
import os

db_path = "db.sqlite3"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT id, title, image FROM tours_tourpackage WHERE image IS NOT NULL AND image != ''")
rows = cursor.fetchall()

media_base = "/home/suxrob/Pictures/travelin/media/"

for tour_id, title, img_path in rows:
    full_path = os.path.join(media_base, img_path)
    if not os.path.exists(full_path):
        print(f"Broken tour image link for {title}. Clearing DB path.")
        cursor.execute("UPDATE tours_tourpackage SET image = '' WHERE id = ?", (tour_id,))

conn.commit()
conn.close()
print("Cleaned up broken tour images!")
