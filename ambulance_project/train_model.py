from ultralytics import YOLO

model = YOLO('yolov8n.pt')

model.train(
    data='./datasets/ambulances/data.yaml',
    epochs=15,
    imgsz=640,
    batch=4,
    name='ambulance_v3',
    device='cpu'
)
