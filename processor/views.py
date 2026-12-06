import cv2
import numpy as np
from pathlib import Path
from django.conf import settings
from django.shortcuts import render
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.utils.text import get_valid_filename

MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

def save_result(image_array, filename):
    """Save an OpenCV image under MEDIA_ROOT and return its browser URL."""
    output_dir = Path("processed")
    ok, encoded = cv2.imencode(Path(filename).suffix or ".jpg", image_array)
    if not ok:
        raise ValueError("Could not encode the processed image.")
    relative_path = str(output_dir / filename)
    saved_path = default_storage.save(relative_path, ContentFile(encoded.tobytes()))
    return settings.MEDIA_URL + saved_path.replace("\\\\", "/")

def home(request):
    return render(request, "processor/home.html")

def process_image(request):
    if request.method != "POST":
        return render(request, "processor/home.html")

    uploaded = request.FILES.get("image")
    operation = request.POST.get("operation", "all")
    if not uploaded:
        return render(request, "processor/home.html", {"error": "Please choose an image."})
    if uploaded.size > MAX_UPLOAD_SIZE:
        return render(request, "processor/home.html", {"error": "Image must be 10 MB or smaller."})
    if Path(uploaded.name).suffix.lower() not in ALLOWED_EXTENSIONS:
        return render(request, "processor/home.html", {"error": "Upload JPG, JPEG, PNG, BMP or WEBP."})

    try:
        raw = np.frombuffer(uploaded.read(), np.uint8)
        image = cv2.imdecode(raw, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("The uploaded file is not a valid image.")

        # The uploaded image is BGR in OpenCV.
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        h, w = image.shape[:2]
        stem = get_valid_filename(Path(uploaded.name).stem) or "image"
        results = []

        def add(title, array, color_mode="rgb"):
            # Convert RGB/gray/HSV-display arrays into BGR for consistent JPEG/PNG saving.
            if color_mode == "rgb":
                output = cv2.cvtColor(array, cv2.COLOR_RGB2BGR)
            elif color_mode == "gray":
                output = array
            else:
                output = cv2.cvtColor(array, cv2.COLOR_RGB2BGR)
            url = save_result(output, f"{stem}_{len(results)+1}_{title.lower().replace(' ', '_')}.png")
            results.append({"title": title, "url": url})

        if operation in ("all", "color"):
            add("RGB", rgb)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            add("Grayscale", gray, "gray")
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            hsv_rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
            add("HSV", hsv_rgb)

        if operation in ("all", "geometry"):
            add("Resized 200 x 200", cv2.resize(rgb, (200, 200)))
            x1, y1, x2, y2 = w // 4, h // 4, 3 * w // 4, 3 * h // 4
            cropped = rgb[y1:y2, x1:x2]
            if cropped.size:
                add("Cropped", cropped)
            add("Rotated 90 degrees", cv2.rotate(rgb, cv2.ROTATE_90_CLOCKWISE))
            add("Horizontal flip", cv2.flip(rgb, 1))
            add("Vertical flip", cv2.flip(rgb, 0))

        if operation in ("all", "filters"):
            blurred = cv2.GaussianBlur(image, (5, 5), 0)
            add("Gaussian blur", cv2.cvtColor(blurred, cv2.COLOR_BGR2RGB))
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            _, threshold = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
            add("Threshold", threshold, "gray")
            edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 100, 200)
            add("Canny edges", edges, "gray")
            contours, _ = cv2.findContours(threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            contour_image = image.copy()
            cv2.drawContours(contour_image, contours, -1, (0, 255, 0), 2)
            add("Contours", cv2.cvtColor(contour_image, cv2.COLOR_BGR2RGB))

        return render(request, "processor/home.html", {
            "results": results,
            "filename": uploaded.name,
            "dimensions": f"{w} × {h}",
            "operation": operation,
        })
    except Exception as exc:
        return render(request, "processor/home.html", {"error": str(exc)})
