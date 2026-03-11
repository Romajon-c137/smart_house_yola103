import cv2
import json
import numpy as np
from django.shortcuts import render
from django.http import StreamingHttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from PIL import Image
import io

from .camera import WebCamera
from .detector_engine import AmbulanceDetector


def index(request):
    return render(request, 'detector/index.html')


def video_feed(request):
    source = request.GET.get('source', '0')
    
    def stream():
        try:
            with WebCamera(source=source) as cam:
                yield from cam.generate_frames()
        except RuntimeError:
            try:
                with WebCamera(source=0) as cam:
                    yield from cam.generate_frames()
            except:
                pass

    return StreamingHttpResponse(
        stream(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


@csrf_exempt
@require_http_methods(["POST"])
def detect_image(request):
    if 'image' not in request.FILES:
        return JsonResponse({'error': 'Поле image обязательно'}, status=400)

    image_file = request.FILES['image']

    pil_image = Image.open(image_file).convert('RGB')
    frame = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

    detector = AmbulanceDetector()
    result = detector.detect(frame)

    return JsonResponse({
        'ambulances_found': result['ambulances_found'],
        'count': result['count'],
        'detections': result['detections'],
        'message': (
            f"Found {result['count']} ambulance(s)!"
            if result['ambulances_found']
            else "No ambulances detected"
        )
    })
