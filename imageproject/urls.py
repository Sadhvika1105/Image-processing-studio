from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from processor import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("process/", views.process_image, name="process_image"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
