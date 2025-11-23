from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Prefetch, Max

from .models import Ruta, Parada, RutaParada
from .serializers import (
    RutaSerializer, RutaCreateUpdateSerializer, RutaConParadasSerializer,
    ParadaSerializer, RutaParadaSerializer
)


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
    search_fields = ['nombre']

    def get_queryset(self):
        """Optimizar queries"""
        return Parada.objects.prefetch_related('rutas')

    @action(detail=True, methods=['get'], url_path='routes')
    def routes(self, request, pk=None):
        """Obtener rutas que pasan por esta parada"""
        parada = self.get_object()
        rutas = parada.rutas.all()
        serializer = RutaSerializer(rutas, many=True)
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
