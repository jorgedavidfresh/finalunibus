from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Ruta, Parada, RutaParada
from usuarios.models import Usuario


class RutaModelTest(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='admin123',
            rol='ADMIN'
        )

    def test_ruta_creation(self):
        ruta = Ruta.objects.create(
            nombre_ruta='Ruta Centro',
            descripcion='Ruta hacia el centro',
            color='#FF0000',
            administrador=self.admin
        )
        self.assertEqual(ruta.nombre_ruta, 'Ruta Centro')
        self.assertEqual(ruta.color, '#FF0000')
        self.assertEqual(str(ruta), 'Ruta Centro')


class ParadaModelTest(TestCase):
    def test_parada_creation(self):
        parada = Parada.objects.create(
            nombre='Parada Central',
            latitud=4.6097,
            longitud=-74.0817
        )
        self.assertEqual(parada.nombre, 'Parada Central')
        self.assertEqual(parada.latitud, 4.6097)
        self.assertEqual(parada.longitud, -74.0817)
        self.assertEqual(str(parada), 'Parada Central')


class RutaParadaModelTest(TestCase):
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
        self.parada = Parada.objects.create(
            nombre='Parada Test',
            latitud=4.6097,
            longitud=-74.0817
        )

    def test_ruta_parada_creation(self):
        ruta_parada = RutaParada.objects.create(
            ruta=self.ruta,
            parada=self.parada,
            orden=1
        )
        self.assertEqual(ruta_parada.ruta, self.ruta)
        self.assertEqual(ruta_parada.parada, self.parada)
        self.assertEqual(ruta_parada.orden, 1)


class RutaAPITest(APITestCase):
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

    def test_list_rutas(self):
        # Sin autenticación debería fallar
        response = self.client.get('/api/rutas/rutas/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_ruta_detail(self):
        # Sin autenticación debería fallar
        response = self.client.get(f'/api/rutas/rutas/{self.ruta.id}/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ParadaAPITest(APITestCase):
    def setUp(self):
        self.parada = Parada.objects.create(
            nombre='Parada Test',
            latitud=4.6097,
            longitud=-74.0817
        )

    def test_list_paradas(self):
        # Sin autenticación debería fallar
        response = self.client.get('/api/rutas/paradas/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_parada_detail(self):
        # Sin autenticación debería fallar
        response = self.client.get(f'/api/rutas/paradas/{self.parada.id}/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
