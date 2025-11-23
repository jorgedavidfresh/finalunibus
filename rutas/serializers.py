from rest_framework import serializers
from .models import Ruta, Parada, RutaParada


class ParadaSerializer(serializers.ModelSerializer):
    """Serializer para paradas"""
    rutas_count = serializers.SerializerMethodField()

    class Meta:
        model = Parada
        fields = ['id', 'nombre', 'latitud', 'longitud', 'rutas_count']

    def get_rutas_count(self, obj):
        return obj.rutas.count()


class RutaParadaSerializer(serializers.ModelSerializer):
    """Serializer para la relación ruta-parada"""
    parada_nombre = serializers.CharField(source='parada.nombre', read_only=True)
    parada_latitud = serializers.FloatField(source='parada.latitud', read_only=True)
    parada_longitud = serializers.FloatField(source='parada.longitud', read_only=True)

    class Meta:
        model = RutaParada
        fields = [
            'id', 'ruta', 'parada', 'orden',
            'parada_nombre', 'parada_latitud', 'parada_longitud'
        ]
        read_only_fields = ['id']


class RutaSerializer(serializers.ModelSerializer):
    """Serializer para rutas"""
    paradas = ParadaSerializer(many=True, read_only=True)
    paradas_ordenadas = serializers.SerializerMethodField()
    buses_count = serializers.SerializerMethodField()
    administrador_nombre = serializers.CharField(source='administrador.get_full_name', read_only=True)

    class Meta:
        model = Ruta
        fields = [
            'id', 'nombre_ruta', 'descripcion', 'color', 'administrador',
            'administrador_nombre', 'paradas', 'paradas_ordenadas', 'buses_count'
        ]
        read_only_fields = ['id']

    def get_paradas_ordenadas(self, obj):
        """Retorna las paradas ordenadas por el campo orden"""
        ruta_paradas = obj.rutaparada_set.select_related('parada').order_by('orden')
        return RutaParadaSerializer(ruta_paradas, many=True).data

    def get_buses_count(self, obj):
        return obj.buses.count()


class RutaCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer para crear/actualizar rutas"""

    class Meta:
        model = Ruta
        fields = ['id', 'nombre_ruta', 'descripcion', 'color', 'administrador']


class RutaConParadasSerializer(serializers.ModelSerializer):
    """Serializer para rutas con gestión de paradas"""
    paradas_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = Ruta
        fields = ['id', 'nombre_ruta', 'descripcion', 'color', 'administrador', 'paradas_ids']

    def validate_paradas_ids(self, value):
        """Validar que no se exceda el límite de 10 paradas por ruta"""
        if len(value) > 10:
            raise serializers.ValidationError("Una ruta no puede tener más de 10 paradas.")
        return value

    def create(self, validated_data):
        paradas_ids = validated_data.pop('paradas_ids', [])
        ruta = super().create(validated_data)

        # Crear relaciones RutaParada con orden
        for orden, parada_id in enumerate(paradas_ids):
            RutaParada.objects.create(
                ruta=ruta,
                parada_id=parada_id,
                orden=orden
            )

        return ruta

    def update(self, instance, validated_data):
        paradas_ids = validated_data.pop('paradas_ids', None)
        ruta = super().update(instance, validated_data)

        if paradas_ids is not None:
            # Eliminar paradas existentes
            instance.rutaparada_set.all().delete()

            # Crear nuevas relaciones con orden
            for orden, parada_id in enumerate(paradas_ids):
                RutaParada.objects.create(
                    ruta=ruta,
                    parada_id=parada_id,
                    orden=orden
                )

        return ruta
