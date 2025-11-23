# 🚌 UniBus - Sistema de Seguimiento de Buses Universitarios

Sistema web desarrollado en Django para el seguimiento en tiempo real de rutas y buses del transporte universitario.

## 📋 Descripción

UniBus es una aplicación web completa que permite:
- **Visualización de rutas** en mapas interactivos con Leaflet
- **Seguimiento de buses** en tiempo real con sus ubicaciones actuales
- **Gestión de paradas** y puntos de recogida
- **Administración completa** de rutas, buses, conductores y usuarios
- **Interfaz moderna y responsive** con Bootstrap 5

## 🚀 Características Principales

- ✅ Mapas interactivos con todas las rutas y paradas
- ✅ Seguimiento en tiempo real de buses
- ✅ Sistema de roles (Administrador, Conductor, Estudiante)
- ✅ Panel de administración completo
- ✅ Interfaz responsive y moderna
- ✅ Tema claro/oscuro
- ✅ Búsqueda y filtrado de rutas

## 🛠️ Tecnologías Utilizadas

- **Backend**: Django 5.1.1, Django REST Framework 3.15.1
- **Frontend**: Bootstrap 5, Leaflet.js, JavaScript (ES6+)
- **Base de datos**: SQLite (desarrollo), PostgreSQL (producción)
- **Autenticación**: JWT (JSON Web Tokens)
- **Documentación API**: DRF Yasg (Swagger/OpenAPI)
- **Lenguaje**: Python 3.12+
- **Contenedor**: Docker & Docker Compose
- **Testing**: Django Test Framework

## 📦 Instalación y Configuración

### Opción 1: Instalación Tradicional

#### Requisitos Previos
- Python 3.12 o superior
- pip (gestor de paquetes de Python)

#### Pasos de Instalación

1. **Clonar o descargar el proyecto**
   ```bash
   cd unibus-main/unibus
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   ```

   **Activar entorno virtual:**
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno (opcional)**
   ```bash
   cp .env.example .env
   # Editar .env con tus configuraciones
   ```

5. **Ejecutar migraciones**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Cargar datos de ejemplo (recomendado)**
   ```bash
   python manage.py load_sample_data
   ```

   Esto creará:
   - Usuarios de prueba (admin, conductores)
   - Rutas de ejemplo
   - Paradas en Bogotá
   - Buses con ubicaciones

7. **Crear superusuario (si no usaste datos de ejemplo)**
   ```bash
   python manage.py createsuperuser
   ```

8. **Ejecutar el servidor**
   ```bash
   python manage.py runserver
   ```

9. **Acceder a la aplicación**
   - Frontend: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/
   - API Docs: http://127.0.0.1:8000/swagger/ (cuando esté habilitado)

### Opción 2: Usando Docker

#### Requisitos Previos
- Docker
- Docker Compose

#### Pasos de Instalación

1. **Clonar o descargar el proyecto**
   ```bash
   cd unibus-main/unibus
   ```

2. **Construir y ejecutar con Docker Compose**
   ```bash
   docker-compose up --build
   ```

3. **Acceder a la aplicación**
   - Frontend: http://localhost:8000/
   - Admin: http://localhost:8000/admin/

### Ejecutar Tests

```bash
# Ejecutar todos los tests
python manage.py test

# Ejecutar tests de una app específica
python manage.py test buses
python manage.py test rutas
python manage.py test usuarios
```

## 🔑 Credenciales de Prueba

Si cargaste los datos de ejemplo, puedes usar:

- **Administrador:**
  - Email: `admin@unibus.edu.co`
  - Password: `admin123`

- **Conductor 1:**
  - Email: `conductor1@unibus.edu.co`
  - Password: `conductor123`

- **Conductor 2:**
  - Email: `conductor2@unibus.edu.co`
  - Password: `conductor123`

## 📱 Uso de la Aplicación

### Para Usuarios
1. **Página Principal**: Visualiza todas las rutas, buses y paradas en un mapa interactivo
2. **Rutas**: Explora todas las rutas disponibles con sus detalles
3. **Buses**: Consulta información de los buses en servicio

### Para Administradores
1. Accede al panel de administración en `/admin/`
2. Gestiona rutas, paradas, buses y usuarios
3. Asigna conductores a buses
4. Configura rutas con sus paradas en orden

## 🗂️ Estructura del Proyecto

```
unibus/
├── buses/          # App de buses y ubicaciones
├── frontend/        # App del frontend público
├── rutas/           # App de rutas y paradas
├── usuarios/        # App de usuarios personalizados
├── unibus/          # Configuración del proyecto
└── manage.py        # Script de gestión de Django
```

## 📝 Modelos Principales

- **Usuario**: Usuarios del sistema con roles (Admin, Conductor, Estudiante)
- **Ruta**: Rutas de transporte con color y descripción
- **Parada**: Puntos de parada con coordenadas geográficas
- **Bus**: Buses con placa, capacidad y conductor asignado
- **UbicacionBus**: Registro de ubicaciones de buses en tiempo real
- **RutaParada**: Relación muchos-a-muchos entre rutas y paradas con orden

## 🔌 API REST

La aplicación incluye una API REST completa con los siguientes endpoints:

### Autenticación
- `POST /api/usuarios/login/` - Login con JWT

### Buses
- `GET /api/buses/buses/` - Listar buses
- `POST /api/buses/buses/` - Crear bus
- `GET /api/buses/buses/{id}/` - Detalle de bus
- `PUT /api/buses/buses/{id}/` - Actualizar bus
- `DELETE /api/buses/buses/{id}/` - Eliminar bus
- `GET /api/buses/ubicaciones/` - Listar ubicaciones
- `POST /api/buses/ubicaciones/` - Crear ubicación
- `GET /api/buses/active/` - Buses activos

### Rutas
- `GET /api/rutas/rutas/` - Listar rutas
- `POST /api/rutas/rutas/` - Crear ruta
- `GET /api/rutas/rutas/{id}/` - Detalle de ruta
- `PUT /api/rutas/rutas/{id}/` - Actualizar ruta
- `DELETE /api/rutas/rutas/{id}/` - Eliminar ruta
- `GET /api/rutas/paradas/` - Listar paradas
- `GET /api/rutas/rutas/{id}/geojson/` - Ruta en formato GeoJSON

### Usuarios
- `GET /api/usuarios/usuarios/` - Listar usuarios
- `POST /api/usuarios/usuarios/` - Crear usuario
- `GET /api/usuarios/usuarios/{id}/` - Detalle de usuario
- `PUT /api/usuarios/usuarios/{id}/` - Actualizar usuario
- `DELETE /api/usuarios/usuarios/{id}/` - Eliminar usuario

### Frontend API
- `GET /api/frontend/bus-locations/` - Ubicaciones de buses para mapa
- `GET /api/frontend/rutas-geojson/` - Rutas en formato GeoJSON

## ⚠️ Notas Importantes

- **SECRET_KEY**: Cambia la `SECRET_KEY` en `unibus/settings.py` antes de desplegar a producción
- **DEBUG**: Está configurado en `True` para desarrollo. Cambiar a `False` en producción
- **Base de datos**: Se usa SQLite para desarrollo. Para producción, considera PostgreSQL o MySQL

## 🎨 Personalización

- Los colores de las rutas se pueden personalizar desde el admin
- El tema claro/oscuro se guarda en el navegador del usuario
- Los estilos se pueden modificar en `frontend/static/frontend/styles.css`

## 📄 Licencia

Proyecto académico desarrollado para el tercer corte.

## 👨‍💻 Autor

Desarrollado como proyecto académico.

---

**¡Listo para presentar!** 🎉
