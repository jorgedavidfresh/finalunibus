from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Bus, UbicacionBus
from rutas.models import Ruta
from usuarios.models import Usuario


class BusModelTest(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='admin123',
            rol='ADMIN'
        )
        self.ruta = Ruta.objects.create(
            nombre_ruta='Ruta Test',
            descripcion='Ruta de prueba',
            color='#FF0000',
            administrador=self.admin
        )

    def test_bus_creation(self):
        bus = Bus.objects.create(
            placa='ABC123',
            capacidad=40,
            ruta_actual=self.ruta
        )
        self.assertEqual(bus.placa, 'ABC123')
        self.assertEqual(bus.capacidad, 40)
        self.assertEqual(str(bus), 'ABC123 (Ruta Test)')


class UbicacionBusModelTest(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='admin123',
            rol='ADMIN'
        )
        self.ruta = Ruta.objects.create(
            nombre_ruta='Ruta Test',
            descripcion='Ruta de prueba',
            color='#FF0000',
            administrador=self.admin
        )
        self.bus = Bus.objects.create(
            placa='ABC123',
            capacidad=40,
            ruta_actual=self.ruta
        )

    def test_ubicacion_creation(self):
        ubicacion = UbicacionBus.objects.create(
            bus=self.bus,
            latitud=4.6097,
            longitud=-74.0817
        )
        self.assertEqual(ubicacion.bus, self.bus)
        self.assertEqual(ubicacion.latitud, 4.6097)
        self.assertEqual(ubicacion.longitud, -74.0817)


class BusAPITest(APITestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='admin123',
            rol='ADMIN'
        )
        self.ruta = Ruta.objects.create(
            nombre_ruta='Ruta Test',
            descripcion='Ruta de prueba',
            color='#FF0000',
            administrador=self.admin
        )
        self.bus = Bus.objects.create(
            placa='ABC123',
            capacidad=40,
            ruta_actual=self.ruta
        )

    def test_list_buses(self):
        # Sin autenticación debería fallar
        response = self.client.get('/api/buses/buses/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_bus_detail(self):
        # Sin autenticación debería fallar
        response = self.client.get(f'/api/buses/buses/{self.bus.id}/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class UbicacionBusAPITest(APITestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='admin123',
            rol='ADMIN'
        )
        self.ruta = Ruta.objects.create(
            nombre_ruta='Ruta Test',
            descripcion='Ruta de prueba',
            color='#FF0000',
            administrador=self.admin
        )
        self.bus = Bus.objects.create(
            placa='ABC123',
            capacidad=40,
            ruta_actual=self.ruta
        )

    def test_create_ubicacion(self):
        # Sin autenticación debería fallar
        data = {
            'bus': self.bus.id,
            'latitud': 4.6097,
            'longitud': -74.0817
        }
        response = self.client.post('/api/buses/ubicaciones/', data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
