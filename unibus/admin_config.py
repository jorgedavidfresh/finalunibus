"""
Configuración personalizada del panel de administrador de Django
Proporciona funcionalidades mejoradas y personalizadas para el admin
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count, Q
from datetime import datetime, timedelta


class CustomAdminSite(admin.AdminSite):
    """Sitio de administración personalizado con tema mejorado"""
    
    site_header = "UniBus - Panel de Administración"
    site_title = "UniBus Admin"
    index_title = "Bienvenido al Panel de Control"
    
    def index(self, request, extra_context=None):
        """Personalizar la página de inicio del admin"""
        from usuarios.models import Usuario
        from buses.models import Bus
        from rutas.models import Ruta
        
        # Calcular estadísticas
        extra_context = extra_context or {}
        
        # Usuarios
        extra_context['usuarios_count'] = Usuario.objects.count()
        extra_context['usuarios_activos'] = Usuario.objects.filter(is_active=True).count()
        extra_context['usuarios_inactivos'] = Usuario.objects.filter(is_active=False).count()
        
        # Buses
        extra_context['buses_count'] = Bus.objects.count()
        extra_context['buses_activos'] = Bus.objects.count()  # No hay campo 'activo' en el modelo Bus

        # Rutas
        extra_context['rutas_count'] = Ruta.objects.count()
        extra_context['rutas_activas'] = Ruta.objects.count()  # No hay campo 'activa' en el modelo Ruta
        
        # Información del usuario actual
        extra_context['usuario_actual'] = request.user
        extra_context['fecha_actual'] = datetime.now()
        
        return super().index(request, extra_context)


class BaseModelAdmin(admin.ModelAdmin):
    """Clase base para todos los ModelAdmin con estilos personalizados"""
    
    list_per_page = 25
    date_hierarchy = None
    search_help_text = "Buscar en los registros..."
    
    class Media:
        css = {
            'all': ('admin/admin_styles.css',)
        }
    
    def get_list_display(self, request):
        """Agregar columna de acciones personalizadas"""
        list_display = super().get_list_display(request)
        if isinstance(list_display, tuple):
            list_display = list(list_display)
        return list_display
    
    def colored_status(self, obj):
        """Mostrar estado con color"""
        if hasattr(obj, 'is_active'):
            status = obj.is_active
            color = '#10b981' if status else '#ef4444'
            text = 'Activo' if status else 'Inactivo'
        elif hasattr(obj, 'activo'):
            status = obj.activo
            color = '#10b981' if status else '#ef4444'
            text = 'Activo' if status else 'Inactivo'
        else:
            return '-'
        
        return format_html(
            '<span style="color: {}; font-weight: 600;">● {}</span>',
            color,
            text
        )
    colored_status.short_description = 'Estado'
    
    def get_readonly_fields(self, request):
        """Agregar campos de solo lectura"""
        readonly = super().get_readonly_fields(request)
        if hasattr(self.model, 'created_at'):
            readonly = list(readonly) + ['created_at', 'updated_at']
        return readonly


class UsuarioAdmin(BaseModelAdmin):
    """Admin personalizado para Usuarios"""
    
    list_display = ('username', 'email', 'get_tipo_usuario', 'colored_status', 'fecha_creacion')
    list_filter = ('is_active', 'tipo_usuario', 'date_joined')
    search_fields = ('username', 'email', 'nombre_completo')
    ordering = ('-date_joined',)
    
    fieldsets = (
        ('Información Personal', {
            'fields': ('username', 'email', 'nombre_completo', 'telefono')
        }),
        ('Tipo de Usuario', {
            'fields': ('tipo_usuario',),
            'description': 'Selecciona el rol del usuario en el sistema'
        }),
        ('Permisos', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Información del Sistema', {
            'fields': ('date_joined', 'last_login'),
            'classes': ('collapse',)
        }),
    )
    
    def get_tipo_usuario(self, obj):
        """Mostrar tipo de usuario con icono"""
        tipos = {
            'estudiante': ('👨‍🎓', '#3b82f6'),
            'conductor': ('🚌', '#f59e0b'),
            'admin': ('👨‍💼', '#ef4444'),
        }
        
        tipo = getattr(obj, 'tipo_usuario', 'estudiante').lower()
        icono, color = tipos.get(tipo, ('❓', '#64748b'))
        
        return format_html(
            '<span style="color: {}; font-weight: 600;">{} {}</span>',
            color,
            icono,
            tipo.capitalize()
        )
    get_tipo_usuario.short_description = 'Tipo'
    
    def fecha_creacion(self, obj):
        """Mostrar fecha de creación formateada"""
        return obj.date_joined.strftime('%d/%m/%Y %H:%M')
    fecha_creacion.short_description = 'Creado'


class BusAdmin(BaseModelAdmin):
    """Admin personalizado para Buses"""
    
    list_display = ('placa', 'capacidad', 'conductor_info', 'acciones')
    list_filter = ('created_at',)
    search_fields = ('placa', 'conductor__username')
    ordering = ('placa',)

    fieldsets = (
        ('Información del Bus', {
            'fields': ('placa', 'capacidad')
        }),
        ('Asignación', {
            'fields': ('conductor', 'ruta_actual'),
            'description': 'Asigna un conductor y una ruta al bus'
        }),
    )
    
    def conductor_info(self, obj):
        """Mostrar información del conductor"""
        if hasattr(obj, 'conductor') and obj.conductor:
            return format_html(
                '<span style="color: #3b82f6; font-weight: 600;">👤 {}</span>',
                obj.conductor.username
            )
        return format_html('<span style="color: #ef4444;">Sin asignar</span>')
    conductor_info.short_description = 'Conductor'
    
    def acciones(self, obj):
        """Mostrar acciones rápidas"""
        edit_url = reverse('admin:buses_bus_change', args=[obj.pk])
        return format_html(
            '<a class="button" href="{}">Editar</a>',
            edit_url
        )
    acciones.short_description = 'Acciones'


class RutaAdmin(BaseModelAdmin):
    """Admin personalizado para Rutas"""

    list_display = ('nombre_ruta', 'administrador', 'cantidad_paradas', 'acciones')
    list_filter = ('created_at',)
    search_fields = ('nombre_ruta', 'descripcion')
    ordering = ('nombre_ruta',)

    fieldsets = (
        ('Información de la Ruta', {
            'fields': ('nombre_ruta', 'descripcion', 'color', 'administrador')
        }),
    )
    
    def cantidad_paradas(self, obj):
        """Mostrar número de paradas"""
        count = obj.paradas.count()
        return format_html(
            '<span style="background: #dbeafe; color: #3b82f6; padding: 0.25rem 0.75rem; border-radius: 20px; font-weight: 600;">🛑 {}</span>',
            count
        )
    cantidad_paradas.short_description = 'Paradas'
    
    def acciones(self, obj):
        """Mostrar acciones rápidas"""
        edit_url = reverse('admin:rutas_ruta_change', args=[obj.pk])
        return format_html(
            '<a class="button" href="{}">Editar</a>',
            edit_url
        )
    acciones.short_description = 'Acciones'


# Personalizar el sitio de admin
admin.site = CustomAdminSite(name='admin')
admin.site.site_header = "UniBus - Panel de Administración"
admin.site.site_title = "UniBus Admin"
admin.site.index_title = "Bienvenido al Panel de Control"
