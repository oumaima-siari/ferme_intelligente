from ultralytics import YOLO

model = YOLO("yolov8n.pt")

ANIMAUX = ["cat", "dog", "cow", "sheep", "horse"]

def detect_animals(frame):
    results = model(frame)

    detections = []

    for r in results:
        for box in r.boxes:

            cls = int(box.cls[0])
            label = model.names[cls]

            if label in ANIMAUX:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)

                detections.append((x1, y1, x2, y2, label))

    return detections