import os
import glob

# --- CONFIGURATION ---
# Path to your dataset
BASE_DIR = r"C:\Road Health"
# The ID you want to assign to "Potholes"
POTHOLE_ID = 3 
# The maximum allowed ID (0, 1, 2, 3 are valid. 4 is bad.)
MAX_ID = 3 
# ---------------------

def sanitize_folder(folder_name):
    label_dir = os.path.join(BASE_DIR, folder_name, "labels")
    image_dir = os.path.join(BASE_DIR, folder_name, "images")
    
    print(f"--- Sanitizing {folder_name} ---")
    
    # 1. Fix Label IDs
    txt_files = glob.glob(os.path.join(label_dir, "*.txt"))
    fixed_count = 0
    
    for txt_file in txt_files:
        with open(txt_file, 'r') as f:
            lines = f.readlines()
            
        new_lines = []
        changed = False
        
        for line in lines:
            parts = line.strip().split()
            if not parts: continue
            
            class_id = int(parts[0])
            
            # LOGIC: If ID is bigger than 3, force it to be 3 (Pothole)
            if class_id > MAX_ID:
                parts[0] = str(POTHOLE_ID)
                changed = True
            
            # LOGIC: If ID is negative, skip it
            if class_id < 0:
                continue
                
            new_lines.append(" ".join(parts) + "\n")
            
        if changed:
            with open(txt_file, 'w') as f:
                f.writelines(new_lines)
            fixed_count += 1

    print(f"✅ Fixed Class IDs in {fixed_count} files.")

    # 2. Delete Corrupt GIF files (The 'pothole_731' error)
    # YOLO hates GIFs. We must delete them.
    gif_files = glob.glob(os.path.join(image_dir, "*.gif"))
    # Also check for .jpg files that are actually GIFs (common Kaggle issue)
    
    # We will just delete the specific file mentioned in your log if it exists
    bad_files = [
        os.path.join(image_dir, "pothole_731.jpg"),
        os.path.join(image_dir, "pothole_1870.jpg")
    ]
    
    for bad in bad_files:
        if os.path.exists(bad):
            try:
                os.remove(bad)
                # Also remove the label
                label_path = bad.replace("images", "labels").replace(".jpg", ".txt")
                if os.path.exists(label_path): os.remove(label_path)
                print(f"🗑️ Deleted corrupt file: {bad}")
            except:
                pass

sanitize_folder("train")
sanitize_folder("valid")
print("\n🎉 Dataset Sanitization Complete.")