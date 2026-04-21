import sqlite3
import shutil
import os

db_path = "db.sqlite3"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

images = {
    'bukhara': '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773830261101.jpg',
    'khiva': '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773830323198.jpg',
    'samarkand': '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773830375016.jpg',
}

dest_dir = "media/destinations/"
os.makedirs(dest_dir, exist_ok=True)

for name, src in images.items():
    cursor.execute("SELECT id, slug FROM tours_destination WHERE name LIKE ?", ('%' + name + '%',))
    row = cursor.fetchone()
    if row:
        dest_id, slug = row
        dst_name = f"{slug}.jpg"
        dst_path = os.path.join(dest_dir, dst_name)
        shutil.copy(src, dst_path)
        
        db_img_path = f"destinations/{dst_name}"
        cursor.execute("UPDATE tours_destination SET image = ? WHERE id = ?", (db_img_path, dest_id))
        print(f"Updated {name} with image {db_img_path}")
    else:
        print(f"Could not find {name} in tours_destination")

conn.commit()
conn.close()
print("Done!")
