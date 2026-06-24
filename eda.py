import os
import glob
import matplotlib.pyplot as plt
import numpy as np

# --- CẤU HÌNH ĐƯỜNG DẪN ---
DATASET_DIR = 'dataset'
SUBSETS = ['train', 'valid', 'test']
CLASS_NAMES = ['Motorcycle', 'Car', 'Bus', 'Truck']

def eda_full_dataset(dataset_dir, subsets, class_names):
    print("="*50)
    print("THỐNG KÊ TOÀN BỘ DATASET")
    print("="*50)

    counts = {subset: {i: 0 for i in range(len(class_names))} for subset in subsets}
    total_images = {subset: 0 for subset in subsets}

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
                        class_id = int(line.split()[0])
                        if class_id in counts[subset]:
                            counts[subset][class_id] += 1
                    except ValueError:
                        pass

    # 2. In bảng thống kê dạng Text
    print(f"{'Tập dữ liệu':<12} | {'Tổng số ảnh':<12} ")
    print("-" * 45)
    for subset in subsets:
        print(f"{subset.upper():<12} | {total_images[subset]:<12}")
    print("\nChi tiết số lượng Bounding Box (Vật thể):")

    header = f"{'Class':<12} | " + " | ".join([f"{s.upper():<8}" for s in subsets])
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    for i, name in enumerate(class_names):
        row = f"{name:<12} | " + " | ".join([f"{counts[s][i]:<8}" for s in subsets])
        print(row)
    print("-" * len(header))

    # 3. Vẽ biểu đồ Grouped Bar Chart
    x = np.arange(len(class_names))
    width = 0.25

    fig, ax = plt.subplots(figsize=(10, 5))
    rects_train = ax.bar(x - width, [counts['train'][i] for i in range(len(class_names))], width, label='Train', color='#1f77b4')
    rects_valid = ax.bar(x,         [counts['valid'][i] for i in range(len(class_names))], width, label='Valid', color='#ff7f0e')
    rects_test  = ax.bar(x + width, [counts['test'][i]  for i in range(len(class_names))], width, label='Test',  color='#2ca02c')
    ax.set_ylabel('Số lượng (Bounding boxes)', fontsize=12)
    ax.set_title('Phân bố số lượng phương tiện trên toàn bộ Dataset', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(class_names, fontsize=11)
    ax.legend(fontsize=11)

    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            if height > 0:
                ax.annotate('{}'.format(height),
                            xy=(rect.get_x() + rect.get_width() / 2, height),
                            xytext=(0, 3),
                            textcoords="offset points",
                            ha='center', va='bottom', fontsize=9)

    autolabel(rects_train)
    autolabel(rects_valid)
    autolabel(rects_test)

    plt.tight_layout()
    plt.show()

eda_full_dataset(DATASET_DIR, SUBSETS, CLASS_NAMES) 