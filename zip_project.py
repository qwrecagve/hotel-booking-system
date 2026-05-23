import zipfile
import os

def zip_project():
    zip_filename = 'project.zip'
    if os.path.exists(zip_filename):
        try:
            os.remove(zip_filename)
        except Exception:
            pass
            
    items_to_zip = ['backend', 'frontend', 'requirements.txt']
    
    print("Fayllar siqilmoqda...")
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for item in items_to_zip:
            if not os.path.exists(item):
                continue
            if os.path.isdir(item):
                for root, dirs, files in os.walk(item):
                    # Skip cache and DB files if any
                    if '__pycache__' in root or '.git' in root or '.pytest_cache' in root:
                        continue
                    for file in files:
                        if file == 'hotel.db': # Let's skip database file so Azure starts with a fresh seeded DB
                            continue
                        file_path = os.path.join(root, file)
                        # Ensure forward slashes for Linux compatibility in Azure
                        arcname = os.path.relpath(file_path, '.')
                        arcname = arcname.replace('\\', '/')
                        zipf.write(file_path, arcname)
                        print(f" Qo'shildi: {arcname}")
            elif os.path.isfile(item):
                arcname = item.replace('\\', '/')
                zipf.write(item, arcname)
                print(f" Qo'shildi: {arcname}")
                
    print("\nproject.zip muvaffaqiyatli yaratildi! (Linux moslik rejimida)")

if __name__ == '__main__':
    zip_project()
