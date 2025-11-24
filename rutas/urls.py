from rest_framework.routers import DefaultRouter
from .api import (
    RutaViewSet,
    ParadaViewSet,
    RutaParadaViewSet,
    ParadaEstadisticaViewSet,
    ParadaFavoritaViewSet,
    NotificacionViewSet,
)

router = DefaultRouter()
router.register(r'rutas', RutaViewSet)
router.register(r'paradas', ParadaViewSet)
router.register(r'ruta-paradas', RutaParadaViewSet)
router.register(r'parada-estadisticas', ParadaEstadisticaViewSet)
router.register(r'parada-favoritas', ParadaFavoritaViewSet, basename='parada-favoritas')
router.register(r'notificaciones', NotificacionViewSet, basename='notificaciones')

urlpatterns = router.urls
