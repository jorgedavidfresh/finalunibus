from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


def default_amenidades():
    """
    Estructura base para las amenidades de la parada.
    Se usa callable para evitar compartir referencias mutables.
    """
    return {
        "techo": False,
        "iluminacion": False,
        "banca": False,
        "accesible": False,
        "seguridad": False,
    }


class Parada(models.Model):
    TIPO_CHOICES = [
        ('normal', 'Normal'),
        ('terminal', 'Terminal'),
        ('intercambio', 'Intercambio'),
        ('expreso', 'Exprés'),
    ]

    ESTADO_CHOICES = [
        ('activa', 'Activa'),
        ('mantenimiento', 'En mantenimiento'),
        ('inactiva', 'Inactiva'),
    ]

    PRIORIDAD_CHOICES = [
        ('principal', 'Principal'),
        ('secundaria', 'Secundaria'),
        ('baja', 'Baja'),
    ]

    nombre = models.CharField(max_length=120)
    codigo = models.CharField(max_length=20, unique=True, blank=True, null=True, help_text="Código único de la parada")
    descripcion = models.TextField(blank=True, help_text="Descripción detallada de la parada")
    direccion = models.CharField(max_length=255, blank=True, help_text="Dirección o referencia corta de la parada")
    zona = models.CharField(max_length=120, blank=True, help_text="Zona o barrio donde se encuentra la parada")
    latitud = models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitud = models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='normal', help_text="Tipo de parada")
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='activa', help_text="Estado operativo")
    prioridad = models.CharField(max_length=20, choices=PRIORIDAD_CHOICES, default='secundaria', help_text="Importancia relativa")
    amenidades = models.JSONField(default=default_amenidades, blank=True, help_text="Características disponibles en la parada")
    tiempo_estimado = models.PositiveIntegerField(default=0, help_text="Tiempo estimado de parada en minutos")
    tiempo_espera_promedio = models.PositiveIntegerField(default=0, help_text="Tiempo promedio de espera (segundos)")
    activa = models.BooleanField(default=True, help_text="Indica si la parada está activa")
    accesible = models.BooleanField(default=False, help_text="Indica si la parada es accesible para sillas de ruedas")
    imagen = models.ImageField(upload_to='paradas_imagenes/', blank=True, null=True, help_text="Foto de la parada")
    ultima_actualizacion = models.DateTimeField(auto_now=True)
    creado_en = models.DateTimeField(default=timezone.now, editable=False)

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"

    def get_rutas_count(self):
        """Retorna el número de rutas que pasan por esta parada"""
        return self.rutas.count()

    class Meta:
        ordering = ['nombre']
        verbose_name = "Parada"
        verbose_name_plural = "Paradas"

class Ruta(models.Model):
    nombre_ruta = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, null=True)
    color = models.CharField(max_length=20, blank=True)
    administrador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='rutas')
    paradas = models.ManyToManyField(Parada, through='RutaParada', related_name='rutas')

    def __str__(self):
        return self.nombre_ruta

class RutaParada(models.Model):
    ruta = models.ForeignKey(Ruta, on_delete=models.CASCADE)
    parada = models.ForeignKey(Parada, on_delete=models.CASCADE)
    orden = models.PositiveIntegerField(default=0)
    hora_programada = models.TimeField(blank=True, null=True, help_text="Hora esperada de paso por la parada")
    tiempo_hacia_siguiente = models.PositiveIntegerField(
        default=0,
        help_text="Tiempo estimado en minutos hasta la siguiente parada"
    )

    class Meta:
        unique_together = ('ruta', 'parada')
        ordering = ['ruta', 'orden']

    def __str__(self):
        return f"{self.ruta.nombre_ruta} - {self.orden} - {self.parada.nombre}"


class ParadaEstadistica(models.Model):
    parada = models.ForeignKey(Parada, on_delete=models.CASCADE, related_name='estadisticas')
    fecha = models.DateField()
    tiempo_espera_promedio = models.PositiveIntegerField(default=0, help_text="Tiempo promedio en segundos")
    pasajeros_promedio = models.PositiveIntegerField(default=0, help_text="Cantidad estimada de pasajeros por día")
    incidencias = models.PositiveIntegerField(default=0, help_text="Total de incidencias registradas")

    class Meta:
        unique_together = ('parada', 'fecha')
        ordering = ['-fecha']
        verbose_name = "Estadística de parada"
        verbose_name_plural = "Estadísticas de paradas"

    def __str__(self):
        return f"{self.parada.nombre} - {self.fecha}"


class ParadaFavorita(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='paradas_favoritas')
    parada = models.ForeignKey(Parada, on_delete=models.CASCADE, related_name='favoritos')
    creado_en = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        unique_together = ('usuario', 'parada')
        verbose_name = "Parada favorita"
        verbose_name_plural = "Paradas favoritas"

    def __str__(self):
        return f"{self.usuario} -> {self.parada.nombre}"


class Notificacion(models.Model):
    """Registro de alertas enviadas a los usuarios"""
    TIPO_CHOICES = [
        ('llegada', 'Bus cercano'),
        ('incidencia', 'Incidencia'),
        ('general', 'Comunicación general'),
    ]
    CANAL_CHOICES = [
        ('push', 'Push/WebSocket'),
        ('email', 'Email'),
        ('sms', 'SMS'),
    ]
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('enviada', 'Enviada'),
        ('fallida', 'Fallida'),
    ]

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notificaciones')
    parada = models.ForeignKey(Parada, on_delete=models.CASCADE, related_name='notificaciones')
    bus = models.ForeignKey('buses.Bus', on_delete=models.SET_NULL, null=True, blank=True, related_name='notificaciones')
    titulo = models.CharField(max_length=120, default="Notificación UniBus")
    mensaje = models.TextField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='llegada')
    canal = models.CharField(max_length=20, choices=CANAL_CHOICES, default='push')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    eta_minutos = models.PositiveIntegerField(null=True, blank=True)
    programada_para = models.DateTimeField(null=True, blank=True)
    enviada_en = models.DateTimeField(null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado_en']
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"

    def __str__(self):
        return f"{self.usuario} - {self.parada} ({self.tipo})"
