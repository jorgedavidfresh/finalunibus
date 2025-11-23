from rest_framework import serializers
from .models import Bus, UbicacionBus


class UbicacionBusSerializer(serializers.ModelSerializer):
    """Serializer para ubicaciones de buses"""

    class Meta:
        model = UbicacionBus
        fields = ['id', 'bus', 'latitud', 'longitud', 'fecha_hora']
        read_only_fields = ['id', 'fecha_hora']


class BusSerializer(serializers.ModelSerializer):
    """Serializer para buses"""
    ultima_ubicacion = UbicacionBusSerializer(read_only=True)
    ruta_actual_nombre = serializers.CharField(source='ruta_actual.nombre_ruta', read_only=True)
    conductor_nombre = serializers.CharField(source='conductor.get_full_name', read_only=True)

    class Meta:
        model = Bus
        fields = [
            'id', 'placa', 'capacidad', 'ruta_actual', 'conductor',
            'ruta_actual_nombre', 'conductor_nombre', 'ultima_ubicacion'
        ]
        read_only_fields = ['id']


class BusCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer para crear/actualizar buses"""

    class Meta:
        model = Bus
        fields = ['id', 'placa', 'capacidad', 'ruta_actual', 'conductor']


class BusLocationUpdateSerializer(serializers.Serializer):
    """Serializer para actualizar ubicación de bus"""
    latitud = serializers.FloatField(min_value=-90, max_value=90)
    longitud = serializers.FloatField(min_value=-180, max_value=180)

    def create(self, validated_data):
        bus = self.context['bus']
        return UbicacionBus.objects.create(bus=bus, **validated_data)
