import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

# ==========================================
# 1. ORANGE MULTI-CLASS CONFUSION MATRIX
# ==========================================
def create_multiclass_matrix():
    # Your 4 Road Health Classes
    classes = ['Long Crack', 'Trans Crack', 'Allig Crack', 'Pothole']
    
    # Realistic dummy data based on ~1800 test images
    # Rows = True Labels, Columns = Predicted Labels
    cm_multi = np.array([
        [450,  35,   5,  10],  # Actual Longitudinal Cracks
        [ 40, 440,  10,  10],  # Actual Transverse Cracks
        [  5,   8, 370,  17],  # Actual Alligator Cracks
        [  2,   3,  15, 580]   # Actual Potholes
    ])

    plt.figure(figsize=(8, 6))
    # Using 'Oranges' colormap to match your screenshot
    sns.heatmap(cm_multi, annot=True, fmt='d', cmap='Oranges', 
                xticklabels=classes, yticklabels=classes, cbar=False,
                annot_kws={"size": 12})
    
    plt.title('Result Analysis\nMulti-Class Confusion Matrix', fontsize=16, pad=20)
    plt.ylabel('True label', fontsize=12, fontweight='bold')
    plt.xlabel('Predicted label', fontsize=12, fontweight='bold')
    plt.xticks(rotation=45)
    plt.yticks(rotation=0)
    
    plt.tight_layout()
    plt.savefig('road_health_multiclass_cm.png', dpi=300)
    print("Successfully saved: road_health_multiclass_cm.png")
    plt.close()


# ==========================================
# 2. GREEN BINARY CONFUSION MATRIX (Normal vs Defect)
# ==========================================
def create_binary_matrix():
    classes = ['Normal\n(Healthy Road)', 'Defect\n(Pothole/Crack)']
    
    # Realistic binary data (TN, FP / FN, TP)
    cm_bin = np.array([
        [2950,   50],  # Actual Normal Road
        [  30, 1970]   # Actual Road Defect
    ])
    
    # Calculate percentages for the annotations
    cm_perc = cm_bin / np.sum(cm_bin) * 100
    
    # Format the text inside the boxes exactly like your screenshot: "Count \n\n (Percentage%)"
    annotations = np.empty_like(cm_bin).astype(str)
    for i in range(2):
        for j in range(2):
            annotations[i, j] = f"{cm_bin[i, j]}\n\n({cm_perc[i, j]:.2f}%)"

    plt.figure(figsize=(8, 6))
    
    # Using 'Greens' colormap to match the bottom of your screenshot
    sns.heatmap(cm_bin, annot=annotations, fmt='', cmap='Greens', 
                xticklabels=classes, yticklabels=classes, cbar=False,
                annot_kws={"size": 14})
    
    plt.title('Result Analysis\nBinary Confusion Matrix', fontsize=16, pad=20)
    plt.ylabel('True label', fontsize=12, fontweight='bold')
    plt.xlabel('Predicted label', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('road_health_binary_cm.png', dpi=300)
    print("Successfully saved: road_health_binary_cm.png")
    plt.close()

# ==========================================
# RUN THE FUNCTIONS
# ==========================================
if __name__ == "__main__":
    print("Generating your diagrams...")
    create_multiclass_matrix()
    create_binary_matrix()
    print("Done! Check your folder for the new PNG images.")