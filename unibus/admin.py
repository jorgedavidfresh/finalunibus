from django.contrib import admin
from django.contrib.auth.models import Group, Permission

# Desregistrar modelos por defecto de Django que no queremos mostrar en la UI del admin
try:
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass
try:
    admin.site.unregister(Permission)
except admin.sites.NotRegistered:
    pass

# Dejar al modelo User gestionado por nuestro admin de usuarios (si aplica), no lo desregistramos aquí

# Personalizar el título del sitio admin
admin.site.site_header = "Panel de Administración UniBus"
admin.site.site_title = "UniBus Admin"
admin.site.index_title = "Bienvenido al Panel de Control"
