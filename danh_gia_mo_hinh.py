from ultralytics import YOLO

model = YOLO('do_an/best.pt')

metrics = model.val(data='do_an/dataset/data.yaml', split='test')