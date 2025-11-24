from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Prefetch, Max
from .models import Ruta, Parada, RutaParada, ParadaEstadistica, ParadaFavorita, Notificacion
from .serializers import (
    RutaSerializer, RutaCreateUpdateSerializer, RutaConParadasSerializer,
    ParadaSerializer, RutaParadaSerializer, ParadaEstadisticaSerializer,
    ParadaFavoritaSerializer, ParadaEtaSerializer, NotificacionSerializer
)


def build_route_eta(ruta):
    """
    Calcula una lista de paradas con ETA aproximado en minutos.
    Se apoya en el campo tiempo_hacia_siguiente y promedios históricos.
    """
    ruta_paradas = ruta.rutaparada_set.select_related('parada').order_by('orden')
    if not ruta_paradas:
        return []

    segmentos = []
    for rp in ruta_paradas:
        if rp.tiempo_hacia_siguiente:
            segmentos.append(rp.tiempo_hacia_siguiente)
        else:
            promedio = (rp.parada.tiempo_espera_promedio or 300) / 60
            segmentos.append(max(1, round(promedio)))

    total_estimado = sum(segmentos) or 1
    acumulado = 0
    resultado = []

    for idx, rp in enumerate(ruta_paradas):
        if idx > 0:
            acumulado += segmentos[idx - 1]
        progreso = int(min(100, round((acumulado / total_estimado) * 100)))
        parada = rp.parada
        resultado.append({
            'id': parada.id,
            'nombre': parada.nombre,
            'codigo': parada.codigo,
            'orden': rp.orden,
            'estado': parada.estado,
            'zona': parada.zona,
            'tipo': parada.tipo,
            'eta_minutos': acumulado,
            'progreso': progreso,
            'amenidades': parada.amenidades,
        })
    return resultado


class RutaViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de rutas"""
    queryset = Ruta.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['administrador']
    search_fields = ['nombre_ruta', 'descripcion']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return RutaCreateUpdateSerializer
        return RutaSerializer

    def get_queryset(self):
        """Optimizar queries con prefetch_related"""
        return Ruta.objects.prefetch_related(
            'paradas',
            Prefetch('rutaparada_set', queryset=RutaParada.objects.select_related('parada').order_by('orden'))
        )

    @action(detail=True, methods=['get'], url_path='stops')
    def stops(self, request, pk=None):
        """Listado Transit-like de paradas con ETA aproximado"""
        ruta = self.get_object()
        paradas_data = build_route_eta(ruta)
        serializer = ParadaEtaSerializer(paradas_data, many=True)
        data = {
            'ruta': {
                'id': ruta.id,
                'nombre': ruta.nombre_ruta,
                'color': ruta.color,
                'total_paradas': len(paradas_data)
            },
            'paradas': serializer.data
        }
        return Response(data)

    @action(detail=True, methods=['post'], url_path='add-parada', url_name='add-parada')
    def add_parada(self, request, pk=None):
        """Añadir una parada a una ruta"""
        ruta = self.get_object()
        parada_id = request.data.get('parada_id')

        if not parada_id:
            return Response({'error': 'parada_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            parada = Parada.objects.get(id=parada_id)
        except Parada.DoesNotExist:
            return Response({'error': 'Parada no encontrada'}, status=status.HTTP_404_NOT_FOUND)

        # Verificar si la parada ya está en la ruta
        if ruta.paradas.filter(id=parada_id).exists():
            return Response({'error': 'La parada ya está en la ruta'}, status=status.HTTP_400_BAD_REQUEST)

        # Verificar límite de paradas (10 máximo por ruta)
        if ruta.paradas.count() >= 10:
            return Response({'error': 'La ruta ya tiene el máximo de 10 paradas'}, status=status.HTTP_400_BAD_REQUEST)

        # Obtener el orden más alto actual y añadir 1
        max_orden = ruta.rutaparada_set.aggregate(max_orden=Max('orden'))['max_orden'] or 0
        orden = max_orden + 1

        # Crear la relación RutaParada
        RutaParada.objects.create(ruta=ruta, parada=parada, orden=orden)

        serializer = self.get_serializer(ruta)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='remove-parada', url_name='remove-parada')
    def remove_parada(self, request, pk=None):
        """Remover una parada de una ruta"""
        ruta = self.get_object()
        parada_id = request.data.get('parada_id')

        if not parada_id:
            return Response({'error': 'parada_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            parada = Parada.objects.get(id=parada_id)
        except Parada.DoesNotExist:
            return Response({'error': 'Parada no encontrada'}, status=status.HTTP_404_NOT_FOUND)

        # Verificar si la parada está en la ruta
        if not ruta.paradas.filter(id=parada_id).exists():
            return Response({'error': 'La parada no está en la ruta'}, status=status.HTTP_400_BAD_REQUEST)

        # Eliminar la relación RutaParada
        ruta.rutaparada_set.filter(parada=parada).delete()

        # Reordenar las paradas restantes
        ruta_paradas = ruta.rutaparada_set.order_by('orden').select_related('parada')
        for index, rp in enumerate(ruta_paradas, start=1):
            rp.orden = index
            rp.save(update_fields=['orden'])

        serializer = self.get_serializer(ruta)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='update-stops')
    def update_stops(self, request, pk=None):
        """Actualizar paradas de una ruta"""
        ruta = self.get_object()
        serializer = RutaConParadasSerializer(ruta, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], url_path='reorder-stops')
    def reorder_stops(self, request, pk=None):
        """Reordenar paradas de una ruta"""
        ruta = self.get_object()
        new_order = request.data.get('orden', [])

        if not new_order:
            return Response({'error': 'Se requiere lista de IDs de paradas'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Actualizar orden de paradas
            for index, parada_id in enumerate(new_order):
                RutaParada.objects.filter(ruta=ruta, parada_id=parada_id).update(orden=index)

            # Retornar paradas ordenadas
            ruta_paradas = ruta.rutaparada_set.select_related('parada').order_by('orden')
            serializer = RutaParadaSerializer(ruta_paradas, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'], url_path='nearby')
    def nearby_stops(self, request):
        """Buscar paradas cercanas a una ubicación"""
        try:
            lat = float(request.query_params.get('lat', 0))
            lng = float(request.query_params.get('lng', 0))
            radius = int(request.query_params.get('radius', 1000))  # metros
        except (ValueError, TypeError):
            return Response({'error': 'Parámetros inválidos'}, status=status.HTTP_400_BAD_REQUEST)

        # Calcular distancia aproximada (fórmula simplificada)
        # En producción usar PostGIS o librería geográfica
        stops = []
        for parada in Parada.objects.filter(activa=True):
            distance = ((lat - parada.latitud) ** 2 + (lng - parada.longitud) ** 2) ** 0.5 * 111000
            if distance <= radius:
                stops.append({
                    'id': parada.id,
                    'nombre': parada.nombre,
                    'latitud': parada.latitud,
                    'longitud': parada.longitud,
                    'tipo': parada.tipo,
                    'distancia': round(distance, 1)
                })

        # Ordenar por distancia
        stops.sort(key=lambda x: x['distancia'])
        return Response({'paradas': stops[:20]})  # Máximo 20 resultados

    @action(detail=True, methods=['get'], url_path='geojson')
    def geojson(self, request, pk=None):
        """Obtener ruta en formato GeoJSON para mapas"""
        ruta = self.get_object()
        ruta_paradas = ruta.rutaparada_set.select_related('parada').order_by('orden')

        # Crear GeoJSON FeatureCollection
        features = []
        coordinates = []

        for rp in ruta_paradas:
            parada = rp.parada
            coordinates.append([parada.longitud, parada.latitud])

            # Feature para cada parada
            features.append({
                "type": "Feature",
                "properties": {
                    "id": parada.id,
                    "name": parada.nombre,
                    "order": rp.orden
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [parada.longitud, parada.latitud]
                }
            })

        # Feature para la línea de la ruta
        if len(coordinates) > 1:
            features.append({
                "type": "Feature",
                "properties": {
                    "id": ruta.id,
                    "name": ruta.nombre_ruta,
                    "color": ruta.color or "#007bff"
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": coordinates
                }
            })

        geojson = {
            "type": "FeatureCollection",
            "features": features
        }

        return Response(geojson)


class ParadaViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de paradas"""
    queryset = Parada.objects.all()
    serializer_class = ParadaSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['estado', 'zona', 'accesible', 'tipo', 'prioridad']
    search_fields = ['nombre', 'codigo', 'zona']
    ordering = ['nombre']

    def get_queryset(self):
        """Optimizar queries"""
        return Parada.objects.prefetch_related('rutas', 'favoritos', 'estadisticas')

    @action(detail=True, methods=['get'], url_path='routes')
    def routes(self, request, pk=None):
        """Obtener rutas que pasan por esta parada"""
        parada = self.get_object()
        rutas = parada.rutas.all()
        serializer = RutaSerializer(rutas, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'], url_path='estadisticas')
    def estadisticas(self, request, pk=None):
        """Histórico de métricas para la parada"""
        parada = self.get_object()
        limit = int(request.query_params.get('limit', 30))
        stats = parada.estadisticas.order_by('-fecha')[:limit]
        serializer = ParadaEstadisticaSerializer(stats, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='toggle-favorito')
    def toggle_favorito(self, request, pk=None):
        """Agregar o quitar una parada de favoritos del usuario"""
        parada = self.get_object()
        favorito, created = ParadaFavorita.objects.get_or_create(usuario=request.user, parada=parada)

        if created:
            serializer = ParadaFavoritaSerializer(favorito)
            return Response({'favorito': True, 'detalle': serializer.data})

        favorito.delete()
        return Response({'favorito': False})

    @action(detail=False, methods=['get'], url_path='favoritas')
    def favoritas(self, request):
        """Listado de paradas favoritas del usuario"""
        favoritos = ParadaFavorita.objects.filter(usuario=request.user).select_related('parada')
        serializer = ParadaFavoritaSerializer(favoritos, many=True)
        return Response(serializer.data)


class RutaParadaViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de relaciones ruta-parada"""
    queryset = RutaParada.objects.all()
    serializer_class = RutaParadaSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['ruta', 'parada']

    def get_queryset(self):
        """Optimizar queries"""
        return RutaParada.objects.select_related('ruta', 'parada').order_by('ruta', 'orden')


class ParadaEstadisticaViewSet(viewsets.ModelViewSet):
    """Gestión del histórico de estadísticas por parada"""
    queryset = ParadaEstadistica.objects.all().select_related('parada')
    serializer_class = ParadaEstadisticaSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['parada', 'fecha']
    ordering = ['-fecha']


class ParadaFavoritaViewSet(viewsets.ModelViewSet):
    """Gestión de paradas favoritas del usuario"""
    serializer_class = ParadaFavoritaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ParadaFavorita.objects.filter(usuario=self.request.user).select_related('parada')

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class NotificacionViewSet(viewsets.ModelViewSet):
    """API para gestionar notificaciones enviadas a usuarios"""
    serializer_class = NotificacionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['estado', 'tipo', 'parada']

    def get_queryset(self):
        qs = Notificacion.objects.select_related('usuario', 'parada', 'bus')
        user = self.request.user
        if user.is_staff or getattr(user, 'rol', '') == 'ADMIN':
            return qs
        return qs.filter(usuario=user)

    def perform_create(self, serializer):
        usuario = serializer.validated_data.get('usuario') or self.request.user
        if not (self.request.user.is_staff or getattr(self.request.user, 'rol', '') == 'ADMIN'):
            usuario = self.request.user
        serializer.save(usuario=usuario)
