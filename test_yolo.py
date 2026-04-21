from ultralytics import YOLO
import cv2

# 1. Load the pre-trained YOLOv11 Nano model (smallest and fastest)
# It will automatically download 'yolo11n.pt' if you don't have it.
print("Downloading/Loading model...")
model = YOLO("yolo11n.pt") 

# 2. Run inference on a sample image provided by Ultralytics
# This checks if the library can process images.
print("Running detection...")
results = model("https://ultralytics.com/images/bus.jpg", show=True)

# 3. Keep the window open until you press a key
print("Detection complete. Check the popup window. Press any key to close.")
cv2.waitKey(0)
cv2.destroyAllWindows()