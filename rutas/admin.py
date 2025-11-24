from django.contrib import admin
from .models import Ruta, Parada, RutaParada, ParadaEstadistica, ParadaFavorita, Notificacion

class RutaParadaInline(admin.TabularInline):
    model = RutaParada
    extra = 1
    fields = ('parada', 'orden', 'hora_programada', 'tiempo_hacia_siguiente')

@admin.register(Ruta)
class RutaAdmin(admin.ModelAdmin):
    list_display = ('nombre_ruta', 'administrador', 'cantidad_paradas')
    search_fields = ('nombre_ruta', 'descripcion')
    list_filter = ('administrador',)
    inlines = [RutaParadaInline]

    def cantidad_paradas(self, obj):
        return obj.paradas.count()
    cantidad_paradas.short_description = 'Nº paradas'

@admin.register(Parada)
class ParadaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'codigo', 'zona', 'tipo', 'estado', 'prioridad', 'activa', 'accesible')
    search_fields = ('nombre', 'codigo', 'zona')
    list_filter = ('tipo', 'estado', 'prioridad', 'activa', 'accesible')
    fieldsets = (
        (None, {
            'fields': ('nombre', 'codigo', 'tipo', 'estado', 'prioridad', 'activa')
        }),
        ('Ubicación', {
            'fields': ('direccion', 'zona', 'latitud', 'longitud')
        }),
        ('Detalles Adicionales', {
            'fields': ('descripcion', 'amenidades', 'tiempo_estimado', 'tiempo_espera_promedio', 'imagen', 'accesible')
        }),
    )


@admin.register(ParadaEstadistica)
class ParadaEstadisticaAdmin(admin.ModelAdmin):
    list_display = ('parada', 'fecha', 'tiempo_espera_promedio', 'pasajeros_promedio', 'incidencias')
    list_filter = ('fecha', 'parada__zona')
    search_fields = ('parada__nombre',)


@admin.register(ParadaFavorita)
class ParadaFavoritaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'parada', 'creado_en')
    list_filter = ('creado_en',)
    search_fields = ('usuario__username', 'parada__nombre')


@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'usuario', 'parada', 'tipo', 'canal', 'estado', 'creado_en')
    list_filter = ('tipo', 'estado', 'canal', 'parada')
    search_fields = ('mensaje', 'usuario__email', 'parada__nombre')
    readonly_fields = ('creado_en', 'enviada_en')
