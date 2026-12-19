from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import FileViewSet, ExperimentViewSet, decisions, metrics, monitoring

router = DefaultRouter()
router.register("files", FileViewSet, basename="file")
router.register("experiments", ExperimentViewSet, basename="experiment")

urlpatterns = [
    path("", include(router.urls)),
    path("decisions/", decisions),
    path("metrics/", metrics),
    path("monitoring/", monitoring),
]
