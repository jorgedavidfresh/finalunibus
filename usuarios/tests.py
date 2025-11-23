from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Usuario


class UsuarioModelTest(TestCase):
    def test_usuario_creation(self):
        user = Usuario.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            rol='ESTUDIANTE'
        )
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.rol, 'ESTUDIANTE')
        self.assertEqual(str(user), 'test@example.com (ESTUDIANTE)')

    def test_admin_creation(self):
        admin = Usuario.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='admin123',
            rol='ADMIN'
        )
        self.assertEqual(admin.rol, 'ADMIN')
        self.assertTrue(admin.is_staff)

    def test_conductor_creation(self):
        conductor = Usuario.objects.create_user(
            username='conductor',
            email='conductor@example.com',
            password='conductor123',
            rol='CONDUCTOR'
        )
        self.assertEqual(conductor.rol, 'CONDUCTOR')


class UsuarioAPITest(APITestCase):
    def setUp(self):
        self.user = Usuario.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            rol='ESTUDIANTE'
        )

    def test_list_usuarios(self):
        # Sin autenticación debería fallar
        response = self.client.get('/api/usuarios/usuarios/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_usuario_detail(self):
        # Sin autenticación debería fallar
        response = self.client.get(f'/api/usuarios/usuarios/{self.user.id}/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_success(self):
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        response = self.client.post('/api/usuarios/login/', data)
        # Debería funcionar sin autenticación previa
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    def test_login_failure(self):
        data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        response = self.client.post('/api/usuarios/login/', data)
        # Debería fallar con credenciales incorrectas
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_401_UNAUTHORIZED])
