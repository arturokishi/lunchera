from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView
from marketplace.views import home_view

from marketplace.views import (
    PaqueteListView, 
    restaurant_dashboard, 
    customer_map,
    restaurant_list,
    crear_paquete,
    editar_paquete,
    eliminar_paquete,
    confirmar_pedido,
    reservar_paquete,
    mis_reservas,
)
from accounts.views import registro_view, custom_logout

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('paquetes/', PaqueteListView.as_view(), name='paquete_list'),
    path('mi-negocio/', restaurant_dashboard, name='restaurant_dashboard'),
    path('explorar/', customer_map, name='customer_map'),
    path('negocios/', restaurant_list, name='restaurant_list'),
    path('mis-reservas/', mis_reservas, name='mis_reservas'),
    path('como-funciona/', TemplateView.as_view(template_name='como_funciona.html'), name='como_funciona'),
    
    # API endpoints
    path('api/crear-paquete/', crear_paquete, name='crear_paquete'),
    path('api/editar-paquete/<int:paquete_id>/', editar_paquete, name='editar_paquete'),
    path('api/eliminar-paquete/<int:paquete_id>/', eliminar_paquete, name='eliminar_paquete'),
    path('api/confirmar-pedido/<int:pedido_id>/', confirmar_pedido, name='confirmar_pedido'),
    path('reservar/<int:paquete_id>/', reservar_paquete, name='reservar_paquete'),
    
    # Authentication
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', custom_logout, name='logout'),
    path('registro/', registro_view, name='registro'),
    path('explorar/', customer_map, name='customer_map'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
