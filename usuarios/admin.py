from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib import messages
from django.utils.translation import ngettext
from django.urls import path
from django.shortcuts import redirect
from .models import Usuario

# Acciones rápidas de Gestión de Roles
def cambiar_rol_estudiante(modeladmin, request, queryset):
    updated = queryset.update(rol='ESTUDIANTE')
    modeladmin.message_user(request, ngettext(
        '%d usuario cambió a rol Estudiante.',
        '%d usuarios cambiaron a rol Estudiante.',
        updated,
    ) % updated, messages.SUCCESS)

def cambiar_rol_administrador(modeladmin, request, queryset):
    updated = queryset.update(rol='ADMIN')
    modeladmin.message_user(request, ngettext(
        '%d usuario cambió a rol Administrador.',
        '%d usuarios cambiaron a rol Administrador.',
        updated,
    ) % updated, messages.SUCCESS)

def cambiar_rol_conductor(modeladmin, request, queryset):
    updated = queryset.update(rol='CONDUCTOR')
    modeladmin.message_user(request, ngettext(
        '%d usuario cambió a rol Conductor.',
        '%d usuarios cambiaron a rol Conductor.',
        updated,
    ) % updated, messages.SUCCESS)

cambiar_rol_estudiante.short_description = "Cambiar rol a Estudiante"
cambiar_rol_administrador.short_description = "Cambiar rol a Administrador"
cambiar_rol_conductor.short_description = "Cambiar rol a Conductor"

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    model = Usuario
    list_display = ('email', 'username', 'rol', 'parada_favorita', 'notificar_antes_min', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('rol', 'is_staff', 'is_active', 'date_joined', 'parada_favorita')
    search_fields = ('email', 'username', 'nombre')
    ordering = ('email',)
    actions = [cambiar_rol_estudiante, cambiar_rol_administrador, cambiar_rol_conductor]

    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Información personal', {'fields': ('nombre', 'parada_favorita', 'notificar_antes_min')}),
        ('Rol y permisos', {'fields': ('rol', 'is_staff', 'is_active', 'groups', 'user_permissions')}),
        ('Fechas importantes', {'fields': ('last_login', 'date_joined'), 'classes': ('collapse',)}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'nombre', 'rol', 'password1', 'password2'),
        }),
    )

    # URL simple para "Gestión de roles" que redirige al changelist con filtros por rol
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('gestion-roles/', self.admin_site.admin_view(self.gestion_roles_view), name='usuarios_gestion_roles'),
        ]
        return custom_urls + urls

    def gestion_roles_view(self, request):
        # Redirigir al listado de usuarios; podríamos aplicar filtros predefinidos por rol
        return redirect('admin:usuarios_usuario_changelist')
