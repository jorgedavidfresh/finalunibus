from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

class Parada(models.Model):
    TIPO_CHOICES = [
        ('normal', 'Normal'),
        ('terminal', 'Terminal'),
        ('intercambio', 'Intercambio'),
        ('expreso', 'Exprés'),
    ]

    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, help_text="Descripción detallada de la parada")
    latitud = models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitud = models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='normal', help_text="Tipo de parada")
    tiempo_estimado = models.PositiveIntegerField(default=0, help_text="Tiempo estimado de parada en minutos")
    activa = models.BooleanField(default=True, help_text="Indica si la parada está activa")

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

    class Meta:
        unique_together = ('ruta', 'parada')
        ordering = ['ruta', 'orden']

    def __str__(self):
        return f"{self.ruta.nombre_ruta} - {self.orden} - {self.parada.nombre}"
