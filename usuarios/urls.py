from rest_framework.routers import DefaultRouter
from django.urls import path
from .api import UsuarioViewSet, LoginView, FavoriteStopView

router = DefaultRouter()
router.register(r'usuarios', UsuarioViewSet)

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('favorite-stop/', FavoriteStopView.as_view(), name='favorite-stop'),
] + router.urls
