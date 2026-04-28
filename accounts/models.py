from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    """Usuario personalizado para México"""
    
    USER_TYPE_CHOICES = (
        ('cliente', 'Cliente'),
        ('negocio', 'Dueño de Negocio'),
        ('admin', 'Administrador'),
    )
    
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='cliente')
    
    # Información personal
    telefono = models.CharField(max_length=15, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    direccion = models.TextField(blank=True)
    
    # Para negocios (restaurantes, tiendas, panaderías, etc.)
    nombre_negocio = models.CharField(max_length=200, blank=True)
    tipo_negocio = models.CharField(max_length=100, blank=True)  # Taqueria, Panaderia, etc.
    direccion_negocio = models.TextField(blank=True)
    latitud = models.FloatField(null=True, blank=True)
    longitud = models.FloatField(null=True, blank=True)
    horario_apertura = models.TimeField(null=True, blank=True)
    horario_cierre = models.TimeField(null=True, blank=True)
    
    # Para clientes
    metodo_pago_predeterminado = models.CharField(max_length=50, blank=True)
    
    # Estados
    es_verificado = models.BooleanField(default=False)
    fecha_registro = models.DateTimeField(default=timezone.now)
    ultimo_acceso = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} - {self.get_user_type_display()}"
    
    class Meta:
        # Table name removed - Django will use default 'accounts_user'
        pass