from django.urls import path
from . import views

app_name = 'frontend'

urlpatterns = [
    path('', views.index, name='index'),
    path('rutas/', views.ruta_list, name='ruta_list'),
    path('rutas/<int:pk>/', views.ruta_detail, name='ruta_detail'),
    path('buses/', views.bus_list, name='bus_list'),
    path('buses/<int:pk>/', views.bus_detail, name='bus_detail'),

    # API endpoints para frontend
    path('api/bus-locations/', views.api_bus_locations, name='api_bus_locations'),
    path('api/routes-geojson/', views.api_routes_geojson, name='api_routes_geojson'),
    path('api/paradas/favoritas/', views.api_paradas_favoritas, name='api_paradas_favoritas'),
    path('api/paradas/<int:pk>/estadisticas/', views.api_parada_estadisticas, name='api_parada_estadisticas'),
    path('api/paradas/<int:pk>/toggle-favorito/', views.api_parada_toggle_favorito, name='api_parada_toggle_favorito'),
]
