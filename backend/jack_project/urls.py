from django.contrib import admin
from django.urls import include, path
from jack_app.backend_views import backend_console

urlpatterns = [
    path("backend/", backend_console, name="backend-console"),
    path("admin/", admin.site.urls),
    path("api/", include("jack_app.urls")),
]
