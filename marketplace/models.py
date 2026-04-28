from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal

class PaqueteSorprendente(models.Model):
    """Paquete sorpresa de comida que se va a desperdiciar"""
    
    ESTADO_CHOICES = (
        ('activo', 'Disponible'),
        ('reservado', 'Reservado'),
        ('vendido', 'Vendido'),
        ('expirado', 'Expirado'),
        ('cancelado', 'Cancelado'),
    )
    
    TIPO_COMIDA_CHOICES = (
        ('tacos', '🌮 Tacos'),
        ('tortas', '🥪 Tortas'),
        ('tamales', '🫔 Tamales'),
        ('elotes', '🌽 Elotes/Esquites'),
        ('churros', '🥨 Churros'),
        ('pozole', '🍲 Pozole'),
        ('pan', '🥖 Pan Dulce'),
        ('cafe', '☕ Café'),
        ('comida_corrida', '🍽️ Comida Corrida'),
        ('antojitos', '🍢 Antojitos'),
        ('postres', '🍰 Postres'),
        ('bebidas', '🥤 Bebidas'),
        ('otro', '📦 Otro'),
    )
    
    # Relación con el negocio
    negocio = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='paquetes',
        limit_choices_to={'user_type': 'negocio'}
    )
    
    # Detalles del paquete
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    precio_original = models.DecimalField(max_digits=8, decimal_places=2)
    precio_descuento = models.DecimalField(max_digits=8, decimal_places=2)
    
    # Tipo de comida
    tipo_comida = models.CharField(max_length=50, choices=TIPO_COMIDA_CHOICES, default='otro')
    
    # Inventario
    cantidad = models.PositiveIntegerField(default=1)
    restantes = models.PositiveIntegerField(default=1)
    
    # Horarios de recolección
    pickup_inicio = models.DateTimeField()
    pickup_fin = models.DateTimeField()
    hora_limite = models.DateTimeField()
    
    # Imágenes (requiere Pillow: pip install Pillow)
    imagen_principal = models.ImageField(upload_to='paquetes/', null=True, blank=True)
    galeria = models.JSONField(default=list, blank=True)
    
    # Información adicional
    informacion_dietetica = models.JSONField(default=list, blank=True)
    incluye = models.TextField(blank=True, help_text="¿Qué incluye el paquete?")
    
    # Estado
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='activo')
    
    # Metadatos
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        nombre = getattr(self.negocio, 'nombre_negocio', str(self.negocio))
        return f"{self.titulo} - {nombre}"
    
    @property
    def porcentaje_descuento(self):
        if self.precio_original > 0:
            return int(((self.precio_original - self.precio_descuento) / self.precio_original) * 100)
        return 0
    
    def reservar(self):
        if self.restantes > 0 and self.estado == 'activo':
            self.restantes -= 1
            if self.restantes == 0:
                self.estado = 'reservado'
            self.save()
            return True
        return False
    
    class Meta:
        ordering = ['-creado_en']
        verbose_name = "Paquete Sorpresa"
        verbose_name_plural = "Paquetes Sorpresa"


class Pedido(models.Model):
    """Pedido de un cliente"""
    
    ESTADO_CHOICES = (
        ('pendiente', 'Pendiente de pago'),
        ('pagado', 'Pagado - Esperando recolección'),
        ('recogido', 'Recogido'),
        ('cancelado', 'Cancelado'),
        ('reembolsado', 'Reembolsado'),
    )
    
    # Relaciones
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pedidos_cliente',
        limit_choices_to={'user_type': 'cliente'}
    )
    paquete = models.ForeignKey(
        PaqueteSorprendente,
        on_delete=models.CASCADE,
        related_name='pedidos'
    )
    
    # Detalles del pedido
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=8, decimal_places=2)
    precio_total = models.DecimalField(max_digits=8, decimal_places=2)
    
    # Pago
    metodo_pago = models.CharField(max_length=50, blank=True)
    payment_intent_id = models.CharField(max_length=200, blank=True)
    estado_pago = models.CharField(max_length=50, default='pendiente')
    
    # Estado
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    
    # Recolección
    recogido_en = models.DateTimeField(null=True, blank=True)
    codigo_recoleccion = models.CharField(max_length=10, blank=True, unique=True)
    
    # Timestamps
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.username}"
    
    def generar_codigo(self):
        import random
        import string
        return ''.join(random.choices(string.digits, k=6))
    
    def save(self, *args, **kwargs):
        if not self.codigo_recoleccion:
            self.codigo_recoleccion = self.generar_codigo()
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-creado_en']
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"


class Resena(models.Model):
    """Reseña de clientes sobre negocios"""
    
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resenas_cliente',
        limit_choices_to={'user_type': 'cliente'}
    )
    paquete = models.ForeignKey(
        PaqueteSorprendente,
        on_delete=models.CASCADE,
        related_name='resenas'
    )
    negocio = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resenas_negocio',
        limit_choices_to={'user_type': 'negocio'}
    )
    
    calificacion = models.PositiveSmallIntegerField(choices=[(i, f"{i} ★") for i in range(1, 6)])
    comentario = models.TextField()
    
    creado_en = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Reseña #{self.id} - {self.calificacion}★"
    
    class Meta:
        unique_together = ['cliente', 'paquete']
        verbose_name = "Reseña"
        verbose_name_plural = "Reseñas"


class Favorito(models.Model):
    """Negocios favoritos de clientes"""
    
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favoritos_cliente',
        limit_choices_to={'user_type': 'cliente'}
    )
    negocio = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favoritos_negocio',
        limit_choices_to={'user_type': 'negocio'}
    )
    
    creado_en = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.cliente.username} sigue a {self.negocio.nombre_negocio}"
    
    class Meta:
        unique_together = ['cliente', 'negocio']
        verbose_name = "Favorito"
        verbose_name_plural = "Favoritos"