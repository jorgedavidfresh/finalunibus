from rest_framework import serializers
from .models import Ruta, Parada, RutaParada, ParadaEstadistica, ParadaFavorita, Notificacion


class ParadaSerializer(serializers.ModelSerializer):
    """Serializer para paradas"""
    rutas_count = serializers.SerializerMethodField()

    class Meta:
        model = Parada
        fields = [
            'id', 'nombre', 'codigo', 'descripcion', 'direccion', 'zona',
            'latitud', 'longitud', 'tipo', 'estado', 'prioridad',
            'amenidades', 'tiempo_estimado', 'tiempo_espera_promedio',
            'activa', 'accesible', 'imagen', 'ultima_actualizacion',
            'creado_en', 'rutas_count'
        ]
        read_only_fields = ('ultima_actualizacion', 'creado_en')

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
            'id', 'ruta', 'parada', 'orden', 'hora_programada',
            'tiempo_hacia_siguiente', 'parada_nombre', 'parada_latitud',
            'parada_longitud'
        ]
        read_only_fields = ['id']


class ParadaEstadisticaSerializer(serializers.ModelSerializer):
    """Serializer para el histórico de métricas de una parada"""

    class Meta:
        model = ParadaEstadistica
        fields = [
            'id', 'parada', 'fecha', 'tiempo_espera_promedio',
            'pasajeros_promedio', 'incidencias'
        ]
        read_only_fields = ['id']


class ParadaFavoritaSerializer(serializers.ModelSerializer):
    """Serializer para paradas favoritas"""
    parada_detalle = ParadaSerializer(source='parada', read_only=True)

    class Meta:
        model = ParadaFavorita
        fields = ['id', 'usuario', 'parada', 'parada_detalle', 'creado_en']
        read_only_fields = ['id', 'usuario', 'creado_en', 'parada_detalle']


class ParadaEtaSerializer(serializers.Serializer):
    """Serializer para representar una parada con ETA calculado al vuelo"""
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    codigo = serializers.CharField(allow_null=True)
    orden = serializers.IntegerField()
    estado = serializers.CharField()
    zona = serializers.CharField(allow_null=True)
    tipo = serializers.CharField()
    eta_minutos = serializers.FloatField()
    progreso = serializers.IntegerField()
    amenidades = serializers.DictField(child=serializers.CharField(), allow_null=True)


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


class NotificacionSerializer(serializers.ModelSerializer):
    """Serializer para notificaciones"""
    parada_nombre = serializers.CharField(source='parada.nombre', read_only=True)
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)

    class Meta:
        model = Notificacion
        fields = [
            'id', 'usuario', 'usuario_email', 'parada', 'parada_nombre', 'bus',
            'titulo', 'mensaje', 'tipo', 'canal', 'estado', 'eta_minutos',
            'programada_para', 'enviada_en', 'creado_en'
        ]
        read_only_fields = ['id', 'creado_en', 'enviada_en', 'usuario_email', 'parada_nombre']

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
