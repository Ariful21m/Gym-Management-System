from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "IronPulse Gym — Admin"
admin.site.site_title = "IronPulse Gym"

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("gym.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
