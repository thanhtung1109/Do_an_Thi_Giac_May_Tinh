import os
import glob
import cv2
import matplotlib.pyplot as plt

IMAGE_DIR = 'dataset/train/images'
LABEL_DIR = 'dataset/train/labels'
CLASS_NAMES = ['Motorcycle', 'Car', 'Bus', 'Truck']

COLORS = [
    (255, 0, 0),    
    (0, 255, 0),    
    (0, 0, 255),    
    (255, 165, 0)   
]

def visualize_yolo_samples(image_dir, label_dir, class_names, colors, num_samples=3):
    print("\n--- TRỰC QUAN HÓA MẪU DỮ LIỆU ---")

    image_files = glob.glob(os.path.join(image_dir, '*.*'))
    image_files = [f for f in image_files if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    if len(image_files) == 0:
        print("Lỗi: Không tìm thấy ảnh nào. Hãy kiểm tra lại IMAGE_DIR.")
        return
    
    sample_images = image_files[:num_samples]
    plt.figure(figsize=(18, 6))

    for i, img_path in enumerate(sample_images):
        img = cv2.imread(img_path)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h_img, w_img, _ = img.shape

        txt_filename = os.path.splitext(os.path.basename(img_path))[0] + '.txt'
        txt_path = os.path.join(label_dir, txt_filename)

        if os.path.exists(txt_path) and os.path.getsize(txt_path) > 0:
            with open(txt_path, 'r') as f:
                for line in f.readlines():
                    data = line.split()
                    if len(data) >= 5:
                        class_id = int(float(data[0]))
                        x_center, y_center, width, height = map(float, data[1:5])
                        x1 = int((x_center - width/2) * w_img)
                        y1 = int((y_center - height/2) * h_img)
                        x2 = int((x_center + width/2) * w_img)
                        y2 = int((y_center + height/2) * h_img)
                        color = colors[class_id] if class_id < len(colors) else (255, 255, 255)
                        cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
                        label_text = class_names[class_id]
                        (text_w, text_h), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                        cv2.rectangle(img, (x1, y1 - text_h - 5), (x1 + text_w, y1), color, -1)
                        cv2.putText(img, label_text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        else:
            cv2.putText(img, "BACKGROUND (No objects)", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)
            
        plt.subplot(1, num_samples, i + 1)
        plt.imshow(img)
        plt.axis('off')
        plt.title(f"Mẫu {i+1}: {os.path.basename(img_path)}")

    plt.tight_layout()
    plt.show()

visualize_yolo_samples(IMAGE_DIR, LABEL_DIR, CLASS_NAMES, COLORS, num_samples=3)