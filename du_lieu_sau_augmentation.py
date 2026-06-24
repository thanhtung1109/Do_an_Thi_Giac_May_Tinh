import os
import glob
import matplotlib.pyplot as plt
import numpy as np

# --- CẤU HÌNH ĐƯỜNG DẪN ---
DATASET_DIR = 'dataset'
SUBSETS = ['train', 'train_augmented']
CLASS_NAMES = ['Motorcycle', 'Car', 'Bus', 'Truck']

def eda_compare_augmentation(dataset_dir, subsets, class_names):
    print("="*60)
    print("BÁO CÁO: HIỆU QUẢ TĂNG CƯỜNG DỮ LIỆU (AUGMENTATION)")
    print("="*60)
    
    counts = {subset: {i: 0 for i in range(len(class_names))} for subset in subsets}
    total_images = {subset: 0 for subset in subsets}
    background_counts = {subset: 0 for subset in subsets}

    # 1. Thu thập dữ liệu
    for subset in subsets:
        label_dir = os.path.join(dataset_dir, subset, 'labels')
        label_files = glob.glob(os.path.join(label_dir, '*.txt'))
        total_images[subset] = len(label_files)

        for file in label_files:
            if os.path.getsize(file) == 0:
                background_counts[subset] += 1
                continue

            with open(file, 'r') as f:
                lines = f.readlines()
                for line in lines:
                    try:
                        class_id = int(float(line.split()[0]))
                        
                        if class_id in counts[subset]:
                            counts[subset][class_id] += 1
                    except ValueError:
                        pass

    # 2. In bảng thống kê dạng Text
    print(f"{'Tập dữ liệu':<18} | {'Tổng số ảnh':<12} ")
    print("-" * 35)
    for subset in subsets:
        print(f"{subset.upper():<18} | {total_images[subset]:<12}")
        
    print("\nChi tiết số lượng Bounding Box (Vật thể):")
    header = f"{'Class':<12} | " + " | ".join([f"{s.upper():<15}" for s in subsets])
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    for i, name in enumerate(class_names):
        row = f"{name:<12} | " + " | ".join([f"{counts[s][i]:<15}" for s in subsets])
        print(row)
    print("-" * len(header))

    # 3. Vẽ biểu đồ Grouped Bar Chart So Sánh
    x = np.arange(len(class_names))
    width = 0.25 

    fig, ax = plt.subplots(figsize=(10, 5))

    rects_train = ax.bar(x - width/2, [counts['train'][i] for i in range(len(class_names))], width, label='Train Gốc (Original)', color='#1f77b4')
    rects_aug = ax.bar(x + width/2, [counts['train_augmented'][i] for i in range(len(class_names))], width, label='Train Đã Tăng Cường (Augmented)', color='#d62728')

    ax.set_ylabel('Số lượng (Bounding boxes)', fontsize=12)
    ax.set_title('So sánh Phân bố Dữ liệu TRƯỚC và SAU khi Augmentation', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(class_names, fontsize=12)
    ax.legend(fontsize=11)
    ax.grid(axis='y', linestyle='--', alpha=0.7) 

    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            if height > 0:
                ax.annotate('{}'.format(height),
                            xy=(rect.get_x() + rect.get_width() / 2, height),
                            xytext=(0, 3),
                            textcoords="offset points",
                            ha='center', va='bottom', fontsize=10, fontweight='bold')

    autolabel(rects_train)
    autolabel(rects_aug)

    plt.tight_layout()
    plt.show()

eda_compare_augmentation(DATASET_DIR, SUBSETS, CLASS_NAMES)