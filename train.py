from ultralytics import YOLO

def main():
    # 1. Load the YOLOv11 Small Model
    # We switch to 'yolo11s.pt' for better accuracy and speed.
    model = YOLO('yolo11s.pt') 

    # 2. Start Training on GPU
    print("Starting YOLOv11 training with safe batch size...")
    
    results = model.train(
        data='data.yaml',
        epochs=50,
        imgsz=640,
        batch=4,            # <--- CHANGED TO 4 (Prevents "Out of Memory" crash)
        name='road_health_new_dataset',
        device=0,
        patience=15,
        exist_ok=True
    )
    
    print("Training finished!")

if __name__ == '__main__':
    main()