from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

class Bus(models.Model):
    ESTADO_CHOICES = [
        ('en_ruta', 'En ruta'),
        ('sin_asignar', 'Sin asignar'),
        ('mantenimiento', 'En mantenimiento'),
        ('fuera_servicio', 'Fuera de servicio'),
    ]

    placa = models.CharField(max_length=20, unique=True)
    capacidad = models.PositiveIntegerField(default=40)
    ruta_actual = models.ForeignKey('rutas.Ruta', on_delete=models.SET_NULL, null=True, blank=True, related_name='buses')
    conductor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='buses')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='sin_asignar')
    ocupacion_actual = models.PositiveIntegerField(default=0, help_text="Cantidad estimada de pasajeros a bordo")
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.placa} ({self.ruta_actual})"

    @property
    def ultima_ubicacion(self):
        return self.ubicaciones.first()

class UbicacionBus(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='ubicaciones')
    latitud = models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitud = models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])
    velocidad = models.FloatField(null=True, blank=True, help_text="Velocidad km/h estimada")
    rumbo = models.IntegerField(null=True, blank=True, help_text="Ángulo 0-359")
    proxima_parada = models.ForeignKey('rutas.Parada', on_delete=models.SET_NULL, null=True, blank=True)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"{self.bus.placa} @ {self.fecha_hora}"
