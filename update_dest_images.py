import os
import django
import sys

# Setup Django environment
sys.path.append('/home/suxrob/Pictures/travelin')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from tours.models import Destination
from django.core.files import File

images = {
    'bukhara': '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773830261101.jpg',
    'khiva': '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773830323198.jpg',
    'samarkand': '/home/suxrob/.gemini/antigravity/brain/d1b700c6-0012-4970-bca8-e44203eb33a3/media__1773830375016.jpg',
}

for dest_name, img_path in images.items():
    if not os.path.exists(img_path):
        print(f"File not found: {img_path}")
        continue
        
    try:
        dest = Destination.objects.filter(name__icontains=dest_name).first()
        if dest:
            with open(img_path, 'rb') as f:
                dest.image.save(f'{dest_name}.jpg', File(f), save=True)
            print(f"✅ Successfully updated image for {dest.name}")
        else:
            print(f"❌ Destination '{dest_name}' not found in DB.")
    except Exception as e:
        print(f"❌ Error for {dest_name}: {e}")

print("Done updating destination images.")
