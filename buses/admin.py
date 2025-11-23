
from django.contrib import admin
from .models import Bus

@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    # Se eliminan campos/funciones de ubicación del bus de la interfaz del admin
    list_display = ('placa', 'ruta_actual', 'conductor', 'capacidad')
    search_fields = ('placa',)
    list_filter = ('ruta_actual',)
    ordering = ('placa',)

    fieldsets = (
        (None, {
            'fields': ('placa', 'capacidad')
        }),
        ('Asignaciones', {
            'fields': ('ruta_actual', 'conductor'),
            'classes': ('collapse',)
        }),
    )

    # Ocultamos posibles campos de ubicación si existieran en el modelo sin modificar el schema
    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        ocultar = {'ubicacion', 'ubicacion_actual', 'ubicacion_tiempo_real', 'latitud', 'longitud'}
        return [f for f in fields if f not in ocultar]
