# Django Image Processing Studio

This project turns the operations in your uploaded Python/Colab code into a web application.

## Features
- Upload an image through a web page.
- RGB, grayscale and HSV conversion.
- Resize to 200 × 200, center crop, rotate 90°, horizontal flip and vertical flip.
- Gaussian blur, binary thresholding, Canny edge detection and contour detection.
- View each result in the browser and download it.

## Important note about the Cats and Dogs Kaggle dataset
Your original code downloads and loops through Cat and Dog folders to process sample images. It does **not** train a model or predict whether a newly uploaded image is a cat or dog. This Django version processes whichever image the user uploads. A cat/dog classifier would be a separate CNN feature.

## Run on Windows

1. Install Python 3.10 or later.
2. Extract the ZIP and open a terminal in the extracted `django_image_processing` folder.
3. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\\Scripts\\activate
   ```

4. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Create database tables:

   ```bash
   python manage.py migrate
   ```

6. Start the server:

   ```bash
   python manage.py runserver
   ```

7. Open this address in your browser:

   `http://127.0.0.1:8000/`

## Run on macOS / Linux

Use `source venv/bin/activate` after creating the virtual environment.

## Project structure

```text
django_image_processing/
│   manage.py
│   requirements.txt
│   README.md
├── imageproject/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── processor/
    ├── views.py
    ├── apps.py
    └── templates/
        └── processor/
            └── home.html
```

## Frontend and backend roles

- **Frontend:** `home.html` provides the upload form, operation selector, results gallery and download links.
- **Backend:** `processor/views.py` receives the uploaded file, uses OpenCV to process it, saves the output under `media/processed/`, and sends result URLs back to the page.
- **Django routing:** `imageproject/urls.py` connects the home and processing URLs.
