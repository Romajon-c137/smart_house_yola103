import cv2
import numpy as np
from ultralytics import YOLO
import os

COLOR_AMBULANCE = (0, 0, 255)
COLOR_OTHER = (0, 255, 0)
COLOR_TEXT_BG = (0, 0, 200)

AMBULANCE_CLASSES = ['ambulance', 'emergency', '0']


class AmbulanceDetector:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        model_path = os.path.join('ml_models', 'ambulance_yolov8.pt')

        if not os.path.exists(model_path):
            print("⚠️  Кастомная модель не найдена. Используется базовая YOLOv8m.")
            print("    Запусти train_model.py для обучения на датасете скорых.")
            model_path = 'yolov8m.pt'

        print(f"🔄 Загружаем модель: {model_path}")
        self.model = YOLO(model_path)
        self.confidence_threshold = 0.45
        self._initialized = True
        print("✅ Модель загружена и готова к работе!")

    def detect(self, frame: np.ndarray) -> dict:
        results = self.model(frame, verbose=False)[0]

        detections = []
        ambulances_found = False
        annotated_frame = frame.copy()

        for box in results.boxes:
            confidence = float(box.conf[0])
            class_id = int(box.cls[0])
            class_name = self.model.names[class_id].lower()

            if confidence < self.confidence_threshold:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

            is_ambulance = any(
                amb_class in class_name
                for amb_class in AMBULANCE_CLASSES
            )

            if is_ambulance:
                ambulances_found = True

            color = COLOR_AMBULANCE if is_ambulance else COLOR_OTHER
            thickness = 3 if is_ambulance else 2

            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, thickness)

            if is_ambulance:
                label = f"AMBULANCE {confidence:.0%}"
            else:
                label = f"{class_name} {confidence:.0%}"

            (text_w, text_h), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            cv2.rectangle(
                annotated_frame,
                (x1, y1 - text_h - 10),
                (x1 + text_w + 5, y1),
                color, -1
            )

            cv2.putText(
                annotated_frame, label,
                (x1 + 2, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (255, 255, 255), 2
            )

            detections.append({
                'class': class_name,
                'is_ambulance': is_ambulance,
                'confidence': round(confidence, 3),
                'bbox': [x1, y1, x2, y2]
            })

        if ambulances_found:
            ambulance_count = sum(1 for d in detections if d['is_ambulance'])
            banner = f"AMBULANCE DETECTED: {ambulance_count}"

            cv2.rectangle(
                annotated_frame,
                (0, 0), (annotated_frame.shape[1], 50),
                (0, 0, 200), -1
            )
            cv2.putText(
                annotated_frame, banner,
                (10, 35), cv2.FONT_HERSHEY_SIMPLEX,
                1.0, (255, 255, 255), 2
            )

        return {
            'annotated_frame': annotated_frame,
            'ambulances_found': ambulances_found,
            'detections': detections,
            'count': sum(1 for d in detections if d['is_ambulance'])
        }
