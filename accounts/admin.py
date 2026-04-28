from django.contrib import admin

# Register your models here.

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type', 'nombre_negocio', 'es_verificado')
    list_filter = ('user_type', 'es_verificado', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Información de Negocio', {'fields': ('user_type', 'telefono', 'avatar', 
                                                'nombre_negocio', 'tipo_negocio', 
                                                'direccion_negocio', 'latitud', 'longitud',
                                                'horario_apertura', 'horario_cierre')}),
        ('Información de Cliente', {'fields': ('direccion', 'metodo_pago_predeterminado')}),
        ('Estados', {'fields': ('es_verificado',)}),
    )

admin.site.register(User, CustomUserAdmin)