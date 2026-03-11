import sys
sys.path.insert(0, '.')

from detector.detector_engine import AmbulanceDetector
import cv2

detector = AmbulanceDetector()

image_path = sys.argv[1] if len(sys.argv) > 1 else 'test_ambulance.jpg'
frame = cv2.imread(image_path)

if frame is None:
    print(f"❌ Файл не найден: {image_path}")
    exit(1)

result = detector.detect(frame)

print(f"Скорых найдено: {result['count']}")
print(f"Обнаружения: {result['detections']}")

cv2.imshow('Результат', result['annotated_frame'])
cv2.waitKey(0)
cv2.destroyAllWindows()
