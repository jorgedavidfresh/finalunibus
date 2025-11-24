from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import Usuario


class UsuarioSerializer(serializers.ModelSerializer):
    """Serializer para usuarios"""
    parada_favorita_nombre = serializers.CharField(source='parada_favorita.nombre', read_only=True)

    class Meta:
        model = Usuario
        fields = [
            'id', 'username', 'email', 'nombre', 'first_name', 'last_name',
            'rol', 'is_active', 'date_joined', 'parada_favorita',
            'parada_favorita_nombre', 'notificar_antes_min'
        ]
        read_only_fields = ['id', 'date_joined', 'parada_favorita_nombre']


class UsuarioCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear usuarios"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = Usuario
        fields = [
            'username', 'email', 'nombre', 'first_name', 'last_name',
            'rol', 'password', 'password_confirm', 'parada_favorita',
            'notificar_antes_min'
        ]

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Las contraseñas no coinciden")
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = Usuario.objects.create_user(**validated_data)
        return user


class UsuarioUpdateSerializer(serializers.ModelSerializer):
    """Serializer para actualizar usuarios"""

    class Meta:
        model = Usuario
        fields = [
            'username', 'email', 'nombre', 'first_name', 'last_name',
            'rol', 'is_active', 'parada_favorita', 'notificar_antes_min'
        ]


class LoginSerializer(serializers.Serializer):
    """Serializer para login"""
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if email and password:
            # Buscar usuario por email
            try:
                user = Usuario.objects.get(email=email)
                username = user.username
            except Usuario.DoesNotExist:
                raise serializers.ValidationError("Credenciales inválidas")

            user = authenticate(username=username, password=password)
            if user:
                if user.is_active:
                    data['user'] = user
                else:
                    raise serializers.ValidationError("Usuario inactivo")
            else:
                raise serializers.ValidationError("Credenciales inválidas")
        else:
            raise serializers.ValidationError("Debe incluir email y password")

        return data


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer para cambiar contraseña"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    new_password_confirm = serializers.CharField(required=True)

    def validate(self, data):
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError("Las nuevas contraseñas no coinciden")
        return data


class UsuarioFavoriteStopSerializer(serializers.ModelSerializer):
    """Serializer para gestionar parada favorita del usuario"""
    parada_favorita_nombre = serializers.CharField(source='parada_favorita.nombre', read_only=True)

    class Meta:
        model = Usuario
        fields = ['parada_favorita', 'parada_favorita_nombre', 'notificar_antes_min']
