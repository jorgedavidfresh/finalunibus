from rest_framework.routers import DefaultRouter
from .api import RutaViewSet, ParadaViewSet, RutaParadaViewSet

router = DefaultRouter()
router.register(r'rutas', RutaViewSet)
router.register(r'paradas', ParadaViewSet)
router.register(r'ruta-paradas', RutaParadaViewSet)

urlpatterns = router.urls
