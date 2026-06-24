import albumentations as A
import cv2
import os
import glob
import shutil 
from tqdm import tqdm

INPUT_IMG_DIR = 'do_an/dataset/train/images'
INPUT_LBL_DIR = 'do_an/dataset/train/labels'

OUTPUT_IMG_DIR = 'do_an/dataset/train_augmented/images'
OUTPUT_LBL_DIR = 'do_an/dataset/train_augmented/labels'


NORMAL_FACTOR = 1 
RARE_FACTOR = 5  
RARE_CLASSES = [2, 3]

# --- 2. ĐỊNH NGHĨA PIPELINE AUGMENTATION ---
transform = A.Compose([
    A.HorizontalFlip(p=0.5),
    A.RandomBrightnessContrast(p=0.5),
    A.GaussNoise(p=0.3),
    A.RandomRain(p=0.1, brightness_coefficient=0.9, drop_width=1, blur_value=3),
    A.ShiftScaleRotate(shift_limit=0.05, scale_limit=0.2, rotate_limit=5, border_mode=cv2.BORDER_CONSTANT, p=0.5),
    A.HueSaturationValue(
        hue_shift_limit=10,
        sat_shift_limit=20,
        val_shift_limit=20,
        p=0.5
    )
], bbox_params=A.BboxParams(format='yolo', label_fields=['class_labels'], min_visibility=0.3))

# --- 3. CÁC HÀM XỬ LÝ NHÃN ---
def read_yolo_label(label_path):
    bboxes = []
    class_labels = []
    if not os.path.exists(label_path) or os.path.getsize(label_path) == 0:
        return bboxes, class_labels

    with open(label_path, 'r') as f:
        for line in f.readlines():
            data = line.strip().split()
            if len(data) >= 5:
                class_labels.append(int(data[0]))
                bboxes.append([float(x) for x in data[1:5]])
    return bboxes, class_labels

def save_yolo_label(label_path, bboxes, class_labels):
    with open(label_path, 'w') as f:
        for bbox, cls_id in zip(bboxes, class_labels):
            line = f"{cls_id} {bbox[0]:.6f} {bbox[1]:.6f} {bbox[2]:.6f} {bbox[3]:.6f}\n"
            f.write(line)

# --- 4. HÀM CHẠY HÀNG LOẠT ---
def augment_entire_dataset(input_img_dir, input_lbl_dir, output_img_dir, output_lbl_dir):
    print(" BẮT ĐẦU AUGMENTATION CÓ CHỌN LỌC (TARGETED OVERSAMPLING)...")

    # Tạo thư mục đầu ra nếu chưa có
    os.makedirs(output_img_dir, exist_ok=True)
    os.makedirs(output_lbl_dir, exist_ok=True)

    image_files = glob.glob(os.path.join(input_img_dir, '*.*'))
    # Lọc chỉ lấy file ảnh
    image_files = [f for f in image_files if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    print(f" Tìm thấy {len(image_files)} ảnh gốc.")
    success_count = 0
    rare_count = 0 

    for img_path in tqdm(image_files, desc="Đang xử lý"):
        base_name = os.path.splitext(os.path.basename(img_path))[0]
        ext = os.path.splitext(img_path)[1]
        lbl_path = os.path.join(input_lbl_dir, base_name + '.txt')

        # --- BƯỚC A: COPY ẢNH GỐC VÀ NHÃN GỐC SANG FOLDER MỚI ---
        new_orig_img_path = os.path.join(output_img_dir, os.path.basename(img_path))
        new_orig_lbl_path = os.path.join(output_lbl_dir, base_name + '.txt')

        shutil.copy(img_path, new_orig_img_path)
        if os.path.exists(lbl_path):
            shutil.copy(lbl_path, new_orig_lbl_path)
        else:
            open(new_orig_lbl_path, 'w').close()

        # --- BƯỚC B: KIỂM TRA NHÃN ĐỂ QUYẾT ĐỊNH SỐ LẦN AUGMENT ---
        bboxes, class_labels = read_yolo_label(lbl_path)

        # Nếu ảnh không có nhãn, bỏ qua bước Augment
        if not bboxes:
            continue

        # Kiểm tra xem trong ảnh này có Bus (2) hoặc Truck (3) không?
        has_rare_class = any(cls in RARE_CLASSES for cls in class_labels)

        if has_rare_class:
            current_factor = RARE_FACTOR
            rare_count += 1
        else:
            current_factor = NORMAL_FACTOR

        # --- BƯỚC C: TIẾN HÀNH AUGMENTATION DỰA TRÊN current_factor ---
        image = cv2.imread(img_path)
        if image is None:
            continue
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        for i in range(current_factor):
            try:
                transformed = transform(image=image, bboxes=bboxes, class_labels=class_labels)
                aug_img = transformed['image']
                aug_bboxes = transformed['bboxes']
                aug_class_labels = transformed['class_labels']

                new_img_name = f"{base_name}_aug_{i}{ext}"
                new_lbl_name = f"{base_name}_aug_{i}.txt"

                new_img_path = os.path.join(output_img_dir, new_img_name)
                new_lbl_path = os.path.join(output_lbl_dir, new_lbl_name)

                cv2.imwrite(new_img_path, cv2.cvtColor(aug_img, cv2.COLOR_RGB2BGR))

                if len(aug_bboxes) > 0:
                    save_yolo_label(new_lbl_path, aug_bboxes, aug_class_labels)
                else:
                    open(new_lbl_path, 'w').close()

                success_count += 1

            except Exception as e:
                continue
    print(f"- Đã sinh thêm thành công tổng cộng {success_count} ảnh augment mới.")

# Thực thi
augment_entire_dataset(INPUT_IMG_DIR, INPUT_LBL_DIR, OUTPUT_IMG_DIR, OUTPUT_LBL_DIR)