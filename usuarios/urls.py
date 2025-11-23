from rest_framework.routers import DefaultRouter
from django.urls import path
from .api import UsuarioViewSet, LoginView

router = DefaultRouter()
router.register(r'usuarios', UsuarioViewSet)

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
] + router.urls
