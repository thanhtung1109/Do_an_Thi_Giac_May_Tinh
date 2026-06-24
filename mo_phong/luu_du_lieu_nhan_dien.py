import cv2
import numpy as np
import csv
import os
from ultralytics import YOLO

if os.path.exists('sort.py'):
    with open('sort.py', 'r') as f:
        lines = f.readlines()
    with open('sort.py', 'w') as f:
        for line in lines:
            if "matplotlib.use('TkAgg')" in line:
                f.write("# " + line)
            else:
                f.write(line)

from sort import Sort

IN_LINES = {
    "N": [(243, 393), (378, 338)],
    "S": [(1706, 719), (1708, 411)],
    "E": [(1155, 231), (1242, 275)],
    "W": [(154, 741), (586, 1077)],
}

OUT_LINES = {
    "N": [(950, 919), (1233, 711)],
    "S": [(768, 369), (897, 313)],
    "E": [(330, 523), (454, 601)],
    "W": [(1101, 343), (1330, 404)],
}

RIGHT_LINES = {
    "N": [(10, 508), (316, 508)],
    "S": [(1378, 378), (1716, 311)],
    "E": [(903, 256), (902, 301)],
    "W": [(843, 1002), (844, 1078)],
}

PADDING = 50

csv_filename = "dem_xe_4_vung_9186.csv"
output_video_path = "ket_qua_4_vung_9186.mp4"

VTYPES = ["Motorcycle", "Car", "Bus", "Truck"]

header = ["Giay"]
for v in VTYPES:
    for z in IN_LINES.keys(): header.append(f"{v}_{z}_In")
    for z in OUT_LINES.keys(): header.append(f"{v}_{z}_Out")
    for z in RIGHT_LINES.keys(): header.append(f"{v}_{z}_Right")

def init_counts():
    return {
        v: {
            "In": {z: 0 for z in IN_LINES.keys()},
            "Out": {z: 0 for z in OUT_LINES.keys()},
            "Right": {z: 0 for z in RIGHT_LINES.keys()}
        } for v in VTYPES
    }
zone_counts_per_sec = init_counts()

model = YOLO('best.pt')
cap = cv2.VideoCapture('IMG_9186.MOV')

fps = round(cap.get(cv2.CAP_PROP_FPS)) or 30
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

tracker = Sort(max_age=120, min_hits=3, iou_threshold=0.15)
vehicle_tracking = {}
frame_count = 0
giay_hien_tai = 1

print(f"Bắt đầu quét AI (Chế độ Cắt Ảnh SAHI 3x3)... Sẽ xuất video ra: {output_video_path}")

def compute_iou(boxA, boxB):
    xA, yA = max(boxA[0], boxB[0]), max(boxA[1], boxB[1])
    xB, yB = min(boxA[2], boxB[2]), min(boxA[3], boxB[3])
    interArea = max(0, xB - xA + 1) * max(0, yB - yA + 1)
    boxAArea = (boxA[2] - boxA[0] + 1) * (boxA[3] - boxA[1] + 1)
    boxBArea = (boxB[2] - boxB[0] + 1) * (boxB[3] - boxB[1] + 1)
    return interArea / float(boxAArea + boxBArea - interArea + 1e-5)

def ccw(A, B, C):
    return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

def intersect(A, B, C, D):
    return ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D)

with open(csv_filename, mode='w', newline='') as file_csv:
    writer = csv.writer(file_csv)
    writer.writerow(header)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        frame_count += 1

        all_boxes, all_scores, all_class_ids = [], [], []
        raw_dets_for_sort = []
        
        slice_w = width // 3
        slice_h = height // 3

        for r in range(3):
            for c in range(3):
                x1_crop = max(0, c * slice_w - PADDING)
                y1_crop = max(0, r * slice_h - PADDING)
                x2_crop = min(width, (c + 1) * slice_w + PADDING)
                y2_crop = min(height, (r + 1) * slice_h + PADDING)
                roi_img = frame[y1_crop:y2_crop, x1_crop:x2_crop]
                results = model.predict(roi_img, conf=0.4, verbose=False)[0]

                for box in results.boxes:
                    bx1, by1, bx2, by2 = box.xyxy[0].cpu().numpy()
                    conf = float(box.conf[0])
                    cls_id = int(box.cls[0])
                    raw_cls = model.names[cls_id]

                    if raw_cls in VTYPES:
                        global_x1 = bx1 + x1_crop
                        global_y1 = by1 + y1_crop
                        global_x2 = bx2 + x1_crop
                        global_y2 = by2 + y1_crop

                        all_boxes.append([int(global_x1), int(global_y1), int(global_x2 - global_x1), int(global_y2 - global_y1)])
                        all_scores.append(conf)
                        all_class_ids.append(raw_cls)

        if len(all_boxes) > 0:
            indices = cv2.dnn.NMSBoxes(all_boxes, all_scores, 0.4, 0.3)
            if len(indices) > 0:
                for i in indices.flatten():
                    gx, gy, gw, gh = all_boxes[i]
                    raw_dets_for_sort.append([gx, gy, gx + gw, gy + gh, all_scores[i], all_class_ids[i]])

        np_dets = np.array([d[:5] for d in raw_dets_for_sort]) if len(raw_dets_for_sort) > 0 else np.empty((0, 5))
        tracked_objects = tracker.update(np_dets)
        active_ids = set()

        for zone_name, line_pts in IN_LINES.items():
            cv2.line(frame, line_pts[0], line_pts[1], (0, 255, 255), 3) # Vạch Vàng
            cv2.putText(frame, f"IN {zone_name}", line_pts[0], cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

        for zone_name, line_pts in OUT_LINES.items():
            cv2.line(frame, line_pts[0], line_pts[1], (0, 0, 255), 3) # Vạch Đỏ
            cv2.putText(frame, f"OUT {zone_name}", line_pts[0], cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            
        for zone_name, line_pts in RIGHT_LINES.items():
            cv2.line(frame, line_pts[0], line_pts[1], (0, 255, 0), 3) # Vạch Xanh lá
            cv2.putText(frame, f"RIGHT {zone_name}", line_pts[0], cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        for track in tracked_objects:
            tx1, ty1, tx2, ty2, track_id = map(int, track[:5])
            x_c, y_c = int((tx1 + tx2) / 2), int((ty1 + ty2) / 2)
            active_ids.add(track_id)

            current_class = "Motorcycle"
            best_iou = 0
            for det in raw_dets_for_sort:
                iou = compute_iou([tx1, ty1, tx2, ty2], det[:4])
                if iou > best_iou:
                    best_iou = iou
                    current_class = det[5]

            if track_id not in vehicle_tracking:
                vehicle_tracking[track_id] = {
                    "counted_in": False,
                    "counted_out": False,
                    "counted_right": False,
                    "frames_since_seen": 0,
                    "path": []
                }

            v_info = vehicle_tracking[track_id]
            v_info["frames_since_seen"] = 0
            v_info["path"].append((x_c, y_c))
            
            if len(v_info["path"]) > 30:
                v_info["path"].pop(0)

            if len(v_info["path"]) >= 2:
                prev_pt = v_info["path"][-2] 
                curr_pt = v_info["path"][-1] 
                
                if not v_info["counted_in"]:
                    for zone_name, line_pts in IN_LINES.items():
                        if intersect(prev_pt, curr_pt, line_pts[0], line_pts[1]):
                            zone_counts_per_sec[current_class]["In"][zone_name] += 1
                            v_info["counted_in"] = True
                            break 
                            
                if not v_info["counted_out"]:
                    for zone_name, line_pts in OUT_LINES.items():
                        if intersect(prev_pt, curr_pt, line_pts[0], line_pts[1]):
                            zone_counts_per_sec[current_class]["Out"][zone_name] += 1
                            v_info["counted_out"] = True
                            break
                            
                if not v_info["counted_right"]:
                    for zone_name, line_pts in RIGHT_LINES.items():
                        if intersect(prev_pt, curr_pt, line_pts[0], line_pts[1]):
                            zone_counts_per_sec[current_class]["Right"][zone_name] += 1
                            v_info["counted_right"] = True
                            break

            box_color = (0, 255, 255) if v_info["counted_in"] else (0, 0, 255) if v_info["counted_out"] else (0, 255, 0) if v_info["counted_right"] else (255, 255, 255)
            cv2.rectangle(frame, (tx1, ty1), (tx2, ty2), box_color, 2)

            label = f"{current_class} {track_id}"
            cv2.putText(frame, label, (tx1, ty1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.circle(frame, (x_c, y_c), 3, (255, 0, 0), -1)

        cv2.putText(frame, f"Giay: {giay_hien_tai}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
        out.write(frame)

        stale_ids = []
        for tid in list(vehicle_tracking.keys()):
            if tid not in active_ids:
                vehicle_tracking[tid]["frames_since_seen"] += 1
                if vehicle_tracking[tid]["frames_since_seen"] > 60:
                    stale_ids.append(tid)
        for tid in stale_ids:
            del vehicle_tracking[tid]

        if frame_count % fps == 0:
            row_data = [giay_hien_tai]
            for v in VTYPES:
                for z in IN_LINES.keys(): row_data.append(zone_counts_per_sec[v]["In"][z])
                for z in OUT_LINES.keys(): row_data.append(zone_counts_per_sec[v]["Out"][z])
                for z in RIGHT_LINES.keys(): row_data.append(zone_counts_per_sec[v]["Right"][z])

            writer.writerow(row_data)
            if giay_hien_tai % 10 == 0:
                print(f"Đã ghi CSV và render video giây thứ {giay_hien_tai}...")

            zone_counts_per_sec = init_counts()
            giay_hien_tai += 1

cap.release()
out.release()
print(f"Hoàn tất! Dữ liệu lưu tại {csv_filename} và {output_video_path}")