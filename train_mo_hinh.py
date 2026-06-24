import torch
from ultralytics import YOLO

print("="*50)
if torch.cuda.is_available():
    print(f" Đã nhận diện được GPU: {torch.cuda.get_device_name(0)}")
else:
    print("CHƯA NHẬN GPU! Hãy bật GPU trong cài đặt Colab/Môi trường của bạn.")
print("="*50)

model = YOLO('yolov8n.pt')
print("\n BẮT ĐẦU HUẤN LUYỆN MÔ HÌNH BASELINE...")
results = model.train(
    data='dataset/data.yaml',
    epochs=50,
    imgsz=640,
    batch=32,
    name='baseline_traffic_yolov8n',
    fliplr=0.0,     
    hsv_h=0.0,     
    hsv_s=0.0,     
    hsv_v=0.0,      
    degrees=0.0,   
    translate=0.0, 
    scale=0.0,      
    mosaic=1.0,
    mixup=0.1,
)