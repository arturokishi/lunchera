

# Register your models here.

from django.contrib import admin
from .models import PaqueteSorprendente, Pedido, Resena, Favorito

@admin.register(PaqueteSorprendente)
class PaqueteAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'negocio', 'precio_original', 'precio_descuento', 'estado', 'creado_en']
    list_filter = ['estado', 'tipo_comida', 'negocio']
    search_fields = ['titulo', 'descripcion']
    readonly_fields = ['creado_en', 'actualizado_en']

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'paquete', 'precio_total', 'estado', 'creado_en']
    list_filter = ['estado', 'metodo_pago']
    search_fields = ['cliente__username', 'codigo_recoleccion']
    readonly_fields = ['creado_en', 'actualizado_en', 'codigo_recoleccion']

@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'negocio', 'calificacion', 'creado_en']
    list_filter = ['calificacion']

@admin.register(Favorito)
class FavoritoAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'negocio', 'creado_en']