import sqlite3
import shutil
import os

db_path = "db.sqlite3"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 1. Fix NULLs so django fallbacks trigger correctly instead of displaying broken icons
cursor.execute("UPDATE tours_tourpackage SET image = NULL WHERE image = ''")
cursor.execute("UPDATE tours_destination SET image = NULL WHERE image = ''")

# 2. Get Wonders of Bukhara tour (which is the 2nd tour in the screenshot)
cursor.execute("SELECT id, slug FROM tours_tourpackage WHERE title LIKE '%Wonders of Bukhara%'")
row = cursor.fetchone()
if row:
    tour_id, slug = row
    src = '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773832718921.png'
    dest_dir = "media/tours/"
    os.makedirs(dest_dir, exist_ok=True)
    dst_name = f"{slug}.png"
    dst_path = os.path.join(dest_dir, dst_name)
    shutil.copy(src, dst_path)
    
    db_img_path = f"tours/{dst_name}"
    cursor.execute("UPDATE tours_tourpackage SET image = ? WHERE id = ?", (db_img_path, tour_id))
    print(f"Updated tour '{slug}' with uploaded image")
else:
    # If not found, just update the second tour in popular sort
    cursor.execute("SELECT id, slug FROM tours_tourpackage ORDER BY created_at DESC LIMIT 1 OFFSET 1")
    row = cursor.fetchone()
    if row:
        tour_id, slug = row
        src = '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773832718921.png'
        dest_dir = "media/tours/"
        os.makedirs(dest_dir, exist_ok=True)
        dst_name = f"{slug}.png"
        dst_path = os.path.join(dest_dir, dst_name)
        shutil.copy(src, dst_path)
        
        db_img_path = f"tours/{dst_name}"
        cursor.execute("UPDATE tours_tourpackage SET image = ? WHERE id = ?", (db_img_path, tour_id))
        print(f"Updated tour '{slug}' with uploaded image")

conn.commit()
conn.close()
print("Done fixing NULLs and updating image 2")
