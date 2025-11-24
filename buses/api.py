from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Prefetch

from .models import Bus, UbicacionBus
from .serializers import (
    BusSerializer, BusCreateUpdateSerializer,
    BusLocationUpdateSerializer, UbicacionBusSerializer,
    BusStatusSerializer
)


class BusViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de buses"""
    queryset = Bus.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['ruta_actual', 'conductor']
    search_fields = ['placa']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return BusCreateUpdateSerializer
        return BusSerializer

    def get_queryset(self):
        """Optimizar queries con prefetch_related"""
        return Bus.objects.prefetch_related(
            Prefetch('ubicaciones', queryset=UbicacionBus.objects.order_by('-fecha_hora')[:1])
        )

    @action(detail=True, methods=['post'], url_path='update-location')
    def update_location(self, request, pk=None):
        """Actualizar ubicación de un bus"""
        bus = self.get_object()
        serializer = BusLocationUpdateSerializer(data=request.data, context={'bus': bus})

        if serializer.is_valid():
            ubicacion = serializer.save()
            return Response(
                UbicacionBusSerializer(ubicacion).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'], url_path='active')
    def active_buses(self, request):
        """Obtener buses activos (con ubicación reciente)"""
        # Considerar buses activos si tienen ubicación en las últimas 24 horas
        from django.utils import timezone
        from datetime import timedelta

        cutoff_time = timezone.now() - timedelta(hours=24)
        active_buses = self.get_queryset().filter(
            ubicaciones__fecha_hora__gte=cutoff_time
        ).distinct()

        serializer = self.get_serializer(active_buses, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'], url_path='status')
    def status(self, request, pk=None):
        """Obtener estado detallado del bus"""
        bus = self.get_object()
        serializer = BusStatusSerializer(bus)
        return Response(serializer.data)


class UbicacionBusViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet solo lectura para ubicaciones de buses"""
    queryset = UbicacionBus.objects.all()
    serializer_class = UbicacionBusSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['bus']

    def get_queryset(self):
        """Ordenar por fecha más reciente"""
        return UbicacionBus.objects.order_by('-fecha_hora')
