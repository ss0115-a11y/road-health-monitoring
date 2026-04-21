import os

# --- CONFIGURATION ---
# Path to the UNZIPPED Kaggle folder (NOT your main project folder)
kag_path = r"C:\Temp_Kaggle" 

# We want to change Class 0 (New Pothole) to Class 3 (Your Pothole ID)
OLD_ID = 0
NEW_ID = 3
# ---------------------

def process_folder(folder_path):
    count = 0
    if not os.path.exists(folder_path):
        print(f"Skipping {folder_path} (Not found)")
        return

    for filename in os.listdir(folder_path):
        if filename.endswith(".txt"):
            file_path = os.path.join(folder_path, filename)
            
            with open(file_path, "r") as f:
                lines = f.readlines()
            
            new_lines = []
            file_changed = False
            
            for line in lines:
                parts = line.strip().split()
                if len(parts) > 0:
                    class_id = int(parts[0])
                    
                    # The Magic Switch
                    if class_id == OLD_ID:
                        parts[0] = str(NEW_ID)
                        file_changed = True
                    
                    new_lines.append(" ".join(parts) + "\n")
            
            # Overwrite file only if we changed something
            if file_changed:
                with open(file_path, "w") as f:
                    f.writelines(new_lines)
                count += 1
                
    print(f"✅ Updated {count} label files in {folder_path}")

# Run on both Train and Valid folders
process_folder(os.path.join(kag_path, "train", "labels"))
process_folder(os.path.join(kag_path, "valid", "labels"))