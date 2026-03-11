import cv2
import numpy as np
from .detector_engine import AmbulanceDetector


class WebCamera:
    def __init__(self, source=0):
        self.source = source
        self.capture = None
        self.detector = AmbulanceDetector()

    def __enter__(self):
        source = self.source
        
        if isinstance(source, str):
            if source.startswith('http'):
                source = source
            elif not source.isdigit():
                raise RuntimeError(f"❌ Неверный источник: {source}")
        
        self.capture = cv2.VideoCapture(source)

        if not self.capture.isOpened():
            raise RuntimeError(
                f"❌ Не удалось открыть камеру (source={self.source}). "
                "Проверь: камера подключена? Используется другим приложением?"
            )

        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.capture.set(cv2.CAP_PROP_FPS, 30)

        return self

    def __exit__(self, *args):
        if self.capture:
            self.capture.release()

    def generate_frames(self):
        while True:
            success, frame = self.capture.read()

            if not success:
                print("⚠️  Не удалось прочитать кадр с камеры")
                break

            result = self.detector.detect(frame)
            annotated = result['annotated_frame']

            ret, buffer = cv2.imencode(
                '.jpg', annotated,
                [cv2.IMWRITE_JPEG_QUALITY, 85]
            )

            if not ret:
                continue

            yield (
                b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n\r\n'
                + buffer.tobytes()
                + b'\r\n'
            )
