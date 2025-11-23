"""
Comando de Django para cargar datos de ejemplo.
Uso: python manage.py load_sample_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from rutas.models import Ruta, Parada, RutaParada
from buses.models import Bus, UbicacionBus
from datetime import datetime, timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Carga datos de ejemplo en la base de datos'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🚌 Creando datos de ejemplo para UniBus...'))
        
        # Crear usuarios
        self.stdout.write('👥 Creando usuarios...')
        admin_user, _ = User.objects.get_or_create(
            email='admin@unibus.edu.co',
            defaults={
                'username': 'admin',
                'nombre': 'Administrador Sistema',
                'rol': 'ADMIN',
                'is_staff': True,
                'is_superuser': True
            }
        )
        admin_user.set_password('admin123')
        admin_user.save()
        
        conductor1, _ = User.objects.get_or_create(
            email='conductor1@unibus.edu.co',
            defaults={
                'username': 'conductor1',
                'nombre': 'Carlos Rodríguez',
                'rol': 'CONDUCTOR'
            }
        )
        conductor1.set_password('conductor123')
        conductor1.save()
        
        conductor2, _ = User.objects.get_or_create(
            email='conductor2@unibus.edu.co',
            defaults={
                'username': 'conductor2',
                'nombre': 'María González',
                'rol': 'CONDUCTOR'
            }
        )
        conductor2.set_password('conductor123')
        conductor2.save()
        
        # Crear paradas (coordenadas de Bogotá y Riohacha)
        self.stdout.write('📍 Creando paradas...')
        paradas_data = [
            {'nombre': 'Universidad Nacional', 'lat': 4.6370, 'lng': -74.0840},
            {'nombre': 'Portal Norte', 'lat': 4.7500, 'lng': -74.0833},
            {'nombre': 'Centro Comercial Santafé', 'lat': 4.6533, 'lng': -74.0836},
            {'nombre': 'Estación TransMilenio Calle 100', 'lat': 4.6811, 'lng': -74.0556},
            {'nombre': 'Parque Simón Bolívar', 'lat': 4.6500, 'lng': -74.0833},
            {'nombre': 'Museo Nacional', 'lat': 4.6167, 'lng': -74.0667},
            {'nombre': 'Plaza de Bolívar', 'lat': 4.5981, 'lng': -74.0758},
            {'nombre': 'Estación de la Sabana', 'lat': 4.6500, 'lng': -74.0833},
            {'nombre': 'Universidad de La Guajira', 'lat': 11.5444, 'lng': -72.9072},
        ]
        
        paradas = []
        for p_data in paradas_data:
            parada, _ = Parada.objects.get_or_create(
                nombre=p_data['nombre'],
                defaults={
                    'latitud': p_data['lat'],
                    'longitud': p_data['lng']
                }
            )
            paradas.append(parada)
        
        # Crear rutas
        self.stdout.write('🗺️  Creando rutas...')
        ruta1, _ = Ruta.objects.get_or_create(
            nombre_ruta='Ruta Norte - Universidad',
            defaults={
                'descripcion': 'Ruta que conecta el Portal Norte con la Universidad Nacional',
                'color': '#0d6efd',
                'administrador': admin_user
            }
        )
        
        # Asignar paradas a ruta 1
        ruta1_paradas = [paradas[1], paradas[2], paradas[0]]
        for idx, parada in enumerate(ruta1_paradas):
            RutaParada.objects.get_or_create(
                ruta=ruta1,
                parada=parada,
                defaults={'orden': idx + 1}
            )
        
        ruta2, _ = Ruta.objects.get_or_create(
            nombre_ruta='Ruta Centro - Universidad',
            defaults={
                'descripcion': 'Ruta que conecta el centro de Bogotá con la Universidad',
                'color': '#198754',
                'administrador': admin_user
            }
        )
        
        ruta2_paradas = [paradas[6], paradas[5], paradas[0]]
        for idx, parada in enumerate(ruta2_paradas):
            RutaParada.objects.get_or_create(
                ruta=ruta2,
                parada=parada,
                defaults={'orden': idx + 1}
            )
        
        ruta3, _ = Ruta.objects.get_or_create(
            nombre_ruta='Ruta Completa',
            defaults={
                'descripcion': 'Ruta que recorre los principales puntos de la ciudad',
                'color': '#ffc107',
                'administrador': admin_user
            }
        )
        
        ruta3_paradas = [paradas[1], paradas[3], paradas[4], paradas[0], paradas[5], paradas[6]]
        for idx, parada in enumerate(ruta3_paradas):
            RutaParada.objects.get_or_create(
                ruta=ruta3,
                parada=parada,
                defaults={'orden': idx + 1}
            )
        
        # Crear buses
        self.stdout.write('🚌 Creando buses...')
        bus1, _ = Bus.objects.get_or_create(
            placa='ABC-123',
            defaults={
                'capacidad': 40,
                'ruta_actual': ruta1,
                'conductor': conductor1
            }
        )
        
        bus2, _ = Bus.objects.get_or_create(
            placa='XYZ-789',
            defaults={
                'capacidad': 35,
                'ruta_actual': ruta2,
                'conductor': conductor2
            }
        )
        
        bus3, _ = Bus.objects.get_or_create(
            placa='DEF-456',
            defaults={
                'capacidad': 45,
                'ruta_actual': ruta3,
                'conductor': conductor1
            }
        )
        
        # Crear ubicaciones recientes
        self.stdout.write('📍 Creando ubicaciones de buses...')
        ahora = datetime.now()
        
        for i in range(5):
            tiempo = ahora - timedelta(minutes=i*10)
            if i < len(ruta1_paradas):
                parada = ruta1_paradas[i]
                lat = parada.latitud + random.uniform(-0.001, 0.001)
                lng = parada.longitud + random.uniform(-0.001, 0.001)
            else:
                parada = ruta1_paradas[-1]
                lat = parada.latitud + random.uniform(-0.002, 0.002)
                lng = parada.longitud + random.uniform(-0.002, 0.002)
            
            UbicacionBus.objects.get_or_create(
                bus=bus1,
                fecha_hora=tiempo,
                defaults={'latitud': lat, 'longitud': lng}
            )
        
        for i in range(4):
            tiempo = ahora - timedelta(minutes=i*12)
            if i < len(ruta2_paradas):
                parada = ruta2_paradas[i]
                lat = parada.latitud + random.uniform(-0.001, 0.001)
                lng = parada.longitud + random.uniform(-0.001, 0.001)
            else:
                parada = ruta2_paradas[-1]
                lat = parada.latitud + random.uniform(-0.002, 0.002)
                lng = parada.longitud + random.uniform(-0.002, 0.002)
            
            UbicacionBus.objects.get_or_create(
                bus=bus2,
                fecha_hora=tiempo,
                defaults={'latitud': lat, 'longitud': lng}
            )
        
        self.stdout.write(self.style.SUCCESS('\n✅ ¡Datos de ejemplo creados exitosamente!'))
        self.stdout.write(f'\n📋 Resumen:')
        self.stdout.write(f'   - Usuarios: {User.objects.count()}')
        self.stdout.write(f'   - Paradas: {Parada.objects.count()}')
        self.stdout.write(f'   - Rutas: {Ruta.objects.count()}')
        self.stdout.write(f'   - Buses: {Bus.objects.count()}')
        self.stdout.write(f'   - Ubicaciones: {UbicacionBus.objects.count()}')
        self.stdout.write(self.style.SUCCESS('\n🔑 Credenciales de acceso:'))
        self.stdout.write('   Admin: admin@unibus.edu.co / admin123')
        self.stdout.write('   Conductor 1: conductor1@unibus.edu.co / conductor123')
        self.stdout.write('   Conductor 2: conductor2@unibus.edu.co / conductor123')

