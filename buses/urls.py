from rest_framework.routers import DefaultRouter
from .api import BusViewSet, UbicacionBusViewSet

router = DefaultRouter()
router.register(r'buses', BusViewSet)
router.register(r'ubicaciones', UbicacionBusViewSet)

urlpatterns = router.urls
