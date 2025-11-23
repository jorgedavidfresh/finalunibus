# TODO: Añadir funcionalidad para agregar paradas en el mapa de la ruta

## Información Recopilada
- El mapa de la ruta se encuentra en `ruta_detail.html` usando Leaflet.js
- Las paradas (ubicaciones) se almacenan en el modelo `Parada` con latitud, longitud y nombre
- Existe API REST para CRUD de paradas (`ParadaViewSet`) y actualización de paradas en rutas (`update-stops`)
- Los usuarios staff pueden editar rutas

## Plan de Implementación
1. Modificar `ruta_detail.html` para agregar botón "Añadir Parada" (solo para staff)
2. Agregar modal para ingresar nombre de la nueva parada
3. Implementar funcionalidad JavaScript para:
   - Habilitar clic en el mapa para colocar marcador temporal
   - Mostrar modal al hacer clic
   - Enviar AJAX para crear nueva parada
   - Actualizar la ruta con la nueva parada
   - Refrescar el mapa dinámicamente
4. Asegurar manejo de CSRF en las peticiones AJAX

## Archivos a Modificar
- `unibus/frontend/templates/frontend/ruta_detail.html`

## Pasos de Implementación
- [ ] Agregar botón "Añadir Parada" en la sección del mapa
- [ ] Crear modal HTML para ingresar nombre de parada
- [ ] Modificar JavaScript del mapa para manejar clics y creación de marcadores temporales
- [ ] Implementar llamadas AJAX para crear parada y actualizar ruta
- [ ] Agregar manejo de errores y feedback al usuario
- [ ] Probar la funcionalidad

## Seguimiento de Progreso
- [ ] Paso 1 completado
- [ ] Paso 2 completado
- [ ] Paso 3 completado
- [ ] Paso 4 completado
- [ ] Paso 5 completado
- [ ] Paso 6 completado
