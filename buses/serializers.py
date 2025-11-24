from rest_framework import serializers
from rutas.models import Parada
from .models import Bus, UbicacionBus


class UbicacionBusSerializer(serializers.ModelSerializer):
    """Serializer para ubicaciones de buses"""

    class Meta:
        model = UbicacionBus
        fields = ['id', 'bus', 'latitud', 'longitud', 'velocidad', 'rumbo', 'proxima_parada', 'fecha_hora']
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
            'estado', 'ocupacion_actual', 'ruta_actual_nombre',
            'conductor_nombre', 'ultima_ubicacion'
        ]
        read_only_fields = ['id']


class BusCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer para crear/actualizar buses"""

    class Meta:
        model = Bus
        fields = ['id', 'placa', 'capacidad', 'ruta_actual', 'conductor', 'estado', 'ocupacion_actual']


class BusLocationUpdateSerializer(serializers.Serializer):
    """Serializer para actualizar ubicación de bus"""
    latitud = serializers.FloatField(min_value=-90, max_value=90)
    longitud = serializers.FloatField(min_value=-180, max_value=180)
    velocidad = serializers.FloatField(required=False, allow_null=True)
    rumbo = serializers.IntegerField(required=False, allow_null=True, min_value=0, max_value=359)
    proxima_parada = serializers.PrimaryKeyRelatedField(queryset=Parada.objects.all(), required=False, allow_null=True)

    def create(self, validated_data):
        bus = self.context['bus']
        return UbicacionBus.objects.create(bus=bus, **validated_data)


class BusStatusSerializer(BusSerializer):
    """Serializer con datos resumidos de estado en tiempo real"""

    class Meta(BusSerializer.Meta):
        fields = BusSerializer.Meta.fields + ['actualizado_en']
